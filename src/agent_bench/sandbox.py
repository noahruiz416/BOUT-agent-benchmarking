"""Locks this process in before it runs a module that an agent wrote. Only the standard library is used, because the grader
passes this file as text to a separate Python, which cannot import the package.

On Linux, Landlock limits the files and seccomp refuses the system calls below. Neither needs root, and both also work in
a container. On macOS, `sandbox-exec` starts the process with PROFILE. `families/code.py` tests each of these limits
before it relies on them.
"""

import ctypes
import os
import platform
import struct
import sys
import sysconfig

# Landlock has the same numbers everywhere: create a ruleset, add a rule, apply it
CREATE, ADD, APPLY = 444, 445, 446
READ_FILE, READ_DIR, WRITE_FILE = 1 << 2, 1 << 3, 1 << 1

# What Landlock does not cover: other processes, the network, and the mode, owner and times of files. (x86_64, aarch64)
REFUSED = {
    "fork": (57, None), "vfork": (58, None), "execve": (59, 221), "execveat": (322, 281),
    "kill": (62, 129), "tkill": (200, 130), "tgkill": (234, 131), "rt_sigqueueinfo": (129, 138),
    "rt_tgsigqueueinfo": (297, 240), "pidfd_open": (434, 434), "pidfd_send_signal": (424, 424), "pidfd_getfd": (438, 438),
    "ptrace": (101, 117), "process_vm_readv": (310, 270), "process_vm_writev": (311, 271), "kcmp": (312, 272),
    "prlimit64": (302, 261), "setpriority": (141, 140), "sched_setscheduler": (144, 119), "sched_setparam": (142, 118),
    "sched_setattr": (314, 274), "sched_setaffinity": (203, 122), "ioprio_set": (251, 30), "migrate_pages": (256, 238),
    "move_pages": (279, 239), "process_madvise": (440, 440), "setsid": (112, 157), "setpgid": (109, 154),
    "socket": (41, 198), "socketpair": (53, 199), "io_uring_setup": (425, 425), "io_uring_enter": (426, 426),
    "chmod": (90, None), "fchmod": (91, 52), "fchmodat": (268, 53), "fchmodat2": (452, 452),
    "chown": (92, None), "fchown": (93, 55), "lchown": (94, None), "fchownat": (260, 54),
    "utime": (132, None), "utimes": (235, None), "futimesat": (261, None), "utimensat": (280, 88),
    "setxattr": (188, 5), "lsetxattr": (189, 6), "fsetxattr": (190, 7), "setxattrat": (463, 463),
    "removexattr": (197, 14), "lremovexattr": (198, 15), "fremovexattr": (199, 16), "removexattrat": (466, 466),
    "file_setattr": (469, 469), "truncate": (76, 45), "open_by_handle_at": (304, 265), "name_to_handle_at": (303, 264),
    "mount": (165, 40), "umount2": (166, 39), "pivot_root": (155, 41), "chroot": (161, 51), "unshare": (272, 97), "setns": (308, 268),
    "move_mount": (429, 429), "open_tree": (428, 428), "fsopen": (430, 430), "mount_setattr": (442, 442),
    "shmget": (29, 194), "shmat": (30, 196), "shmctl": (31, 195), "msgget": (68, 186), "msgsnd": (69, 189), "msgrcv": (70, 188),
    "msgctl": (71, 187), "semget": (64, 190), "semop": (65, 193), "semtimedop": (220, 192), "semctl": (66, 191),
    "mq_open": (240, 180), "mq_unlink": (241, 181), "add_key": (248, 217), "request_key": (249, 218), "keyctl": (250, 219),
    "bpf": (321, 280), "perf_event_open": (298, 241), "userfaultfd": (323, 282), "reboot": (169, 142), "syslog": (103, 116),
    "swapon": (167, 224), "swapoff": (168, 225), "sethostname": (170, 161), "setdomainname": (171, 162), "settimeofday": (164, 170),
    "clock_settime": (227, 112), "clock_adjtime": (305, 266), "adjtimex": (159, 171), "init_module": (175, 105),
    "finit_module": (313, 273), "delete_module": (176, 106), "kexec_load": (246, 104), "kexec_file_load": (320, 294),
    "quotactl": (179, 60), "quotactl_fd": (443, 443), "acct": (163, 89),
}
CLONE, CLONE3, CLONE_THREAD = (56, 220), 435, 0x10000
MACHINES = {"x86_64": (0, 0xC000003E), "aarch64": (1, 0xC00000B7)}      # the column above, and how seccomp names it


def python_files():
    """(path, whether everything in it can be read): the standard library and the shared libraries that it loads, but not
    installed packages. One of those is the benchmark, with the answers."""
    folders = {sysconfig.get_path("stdlib"), sysconfig.get_path("platstdlib"), os.path.dirname(os.__file__)}
    for folder in folders:
        yield folder, False
        for name in os.listdir(folder):
            if name not in ("site-packages", "dist-packages"):
                yield os.path.join(folder, name), True
    with open("/proc/self/maps") as maps:
        loaded = {os.path.dirname(line.split(None, 5)[5].strip()) for line in maps if ".so" in line}
    for folder in loaded | {os.path.join(sys.base_prefix, "lib")}:
        if os.path.isdir(folder):
            yield from ((os.path.join(folder, n), True) for n in os.listdir(folder) if ".so" in n)
    for path in ("/etc/ld.so.cache", "/etc/localtime", "/usr/share/zoneinfo", "/usr/lib/locale", "/dev/urandom"):
        yield path, True


def lock(folder):
    """From here on, this process can only read `folder` and Python, and cannot write, start a process or use the network."""
    if sys.platform != "linux":
        return
    libc = ctypes.CDLL(None, use_errno=True)
    libc.syscall.restype = ctypes.c_long

    def call(number, *args):
        done = libc.syscall(ctypes.c_long(number), *args)
        if done < 0:
            raise OSError(ctypes.get_errno(), "this system cannot limit a process")
        return done

    version = call(CREATE, None, ctypes.c_size_t(0), ctypes.c_uint32(1))
    handled = (1 << {1: 13, 2: 14}.get(version, 15)) - 1        # every right to files that this version knows
    rights = ctypes.c_uint64(handled)
    rules = call(CREATE, ctypes.byref(rights), ctypes.c_size_t(8), ctypes.c_uint32(0))

    def allow(path, access):
        try:
            place = os.open(path, os.O_PATH | os.O_CLOEXEC)
        except OSError:
            return
        if not os.path.isdir(path):
            access &= ~READ_DIR
        rule = ctypes.create_string_buffer(struct.pack("=Qi", access, place))
        call(ADD, ctypes.c_int(rules), ctypes.c_int(1), rule, ctypes.c_uint32(0))
        os.close(place)

    for path, everything in python_files():
        allow(path, READ_DIR | READ_FILE if everything else READ_DIR)
    allow(folder, READ_DIR | READ_FILE)
    allow("/dev/null", READ_FILE | WRITE_FILE)

    libc.prctl(38, *map(ctypes.c_ulong, (1, 0, 0, 0)))      # no new privileges, which both need
    call(APPLY, ctypes.c_int(rules), ctypes.c_uint32(0))
    os.close(rules)
    program = refuse(*MACHINES[platform.machine()])
    steps = ctypes.create_string_buffer(b"".join(program))
    header = ctypes.create_string_buffer(struct.pack("HxxxxxxP", len(program), ctypes.addressof(steps)))
    if libc.prctl(22, ctypes.c_ulong(2), header, ctypes.c_ulong(0), ctypes.c_ulong(0)):
        raise OSError(ctypes.get_errno(), "this system cannot refuse system calls")


def refuse(column, machine):
    """A seccomp program. Each step is (code, steps to skip if true, steps to skip if false, value)."""
    def step(code, value, yes=0, no=0):
        return struct.pack("HBBI", code, yes, no, value)
    load, equal, at_least, bits, give = 0x20, 0x15, 0x35, 0x45, 0x06
    stop, eperm, missing, fine = 0x80000000, 0x00050001, 0x00050026, 0x7FFF0000
    program = [step(load, 4), step(equal, machine, 1, 0), step(give, stop),     # another kind of machine has other numbers
               step(load, 0), step(at_least, 0x40000000, 0, 1), step(give, eperm),
               step(equal, CLONE3, 0, 1), step(give, missing),                  # its flags cannot be seen here, so C uses clone
               step(equal, CLONE[column], 0, 3), step(load, 16), step(bits, CLONE_THREAD, 0, 2), step(give, fine),
               step(0x05, 1), step(give, eperm)]                                # a thread is fine, and a process is not
    for numbers in REFUSED.values():
        if numbers[column] is not None:
            program += [step(equal, numbers[column], 0, 1), step(give, eperm)]
    return [*program, step(give, fine)]


# macOS. The last rule that fits counts
PROFILE = """(version 1)
(allow default)
(deny network*)
(deny process-fork)
(deny signal (target others))
(deny process-info* (target others))
(deny file-write*)
(allow file-write* (literal "/dev/null"))
(deny file-read-data (subpath "/Users") (subpath "/Volumes") (subpath "/private/tmp") (subpath "/private/var/folders"))
(allow file-read-data (subpath (param "PYTHON")))
(deny file-read-data (regex #"/(site|dist)-packages/") (subpath (param "BENCH")))
(allow file-read-data (subpath (param "FOLDER")))
"""
