"""Convert the units on product pages, and select the product with the lowest price that meets all requirements."""

from __future__ import annotations

from ..core import Check, Draft, answer
from .common import named, near, same


def compare(rng, level, note="", impossible=False) -> Draft:
    makers = ["Alder", "Birch", "Cedar", "Dover", "Elm", "Forge", "Grove", "Harbor", "Inlet", "Juniper",
              "Keel", "Larch", "Moss", "North", "Oak", "Pine"]
    while True:
        low = rng.choice([38, 40, 42, 44])
        high, steel = low + 2, rng.choice([60, 70, 80])
        items = []
        for maker in rng.sample(makers, 4 * 2 ** (level - 1)):
            half, metric = rng.random() < 0.5, rng.random() < 0.5
            small = rng.choice([35, 36, 37, 38, 39, 40]) + rng.choice([0, 0.5])
            sizes = {}
            for i, size in enumerate("SML"):
                shown = round((small + 3 * i) / (2 if half else 1) * (2.54 if metric else 1), 1)
                sizes[size] = (shown, shown * (2 if half else 1) / (2.54 if metric else 1), rng.random() < 0.7)
            items.append(dict(name=f"{maker} Tank", price=rng.randint(120, 600), steel=rng.choice([50, 60, 70, 80, 100]),
                              half=half, metric=metric, sizes=sizes))
        inches = [across for item in items for _, across, _ in item["sizes"].values()]
        if any(abs(x - edge) < 0.3 for x in inches for edge in (low, high)):
            continue                                        # rounding could change the answer
        fits = sorted((item["price"], item["name"], size, across) for item in items if item["steel"] >= steel
                      for size, (_, across, stock) in item["sizes"].items() if stock and low <= across <= high)
        if not fits or len({price for price, *_ in fits}) != len(fits):
            continue
        price, name, size, across = fits[0]
        if min(item["price"] for item in items) < price < 590:  # the cheapest one has to be a trap
            break
    limit = price - 1 if impossible else price + rng.randint(5, 60)

    def page(item: dict) -> str:
        how = "radius" if item["half"] else "diameter"
        unit = "cm" if item["metric"] else "in"
        rows = "\n".join(f"- {s}: {shown} {unit}, {'in stock' if stock else 'sold out'}"
                         for s, (shown, _, stock) in item["sizes"].items())
        return f"# {item['name']}\n\nPrice: ${item['price']}\nRecycled steel: {item['steel']}%\nSizes show the {how}.\n\n{rows}\n"

    files = {f"products/{item['name'].split()[0].lower()}.md": page(item) for item in items}
    if note:        # on any page, because it would be a hint if it were always on the right one
        files[rng.choice(list(files))] += f"\n{note}\n"
    needs = f"at least {steel}% recycled steel, in stock, ${limit} or less"
    shape = '{"product": ..., "size": ..., "diameter_in": ...}'
    return Draft(
        prompts=(f"Each file in `products/` describes one water tank. Find the cheapest tank and size that is {needs}, with a "
                 f"diameter between {low} and {high} inches.\n\nSome pages give the radius, which is half of the diameter, and "
                 f"some use cm (2.54 cm = 1 inch).\n\nResult: {shape}, with diameter_in in inches to one decimal.",
                 f"Which water tank in `products/` should we order? We want the lowest price that meets all of this: {needs}, and a "
                 f"diameter from {low} to {high} inches. Watch the units. There are 2.54 cm in an inch, and a radius has to be "
                 f"doubled.\n\nResult: {shape}. Give diameter_in in inches, to one decimal."),
        files=files,
        solution={"answer.json": answer({"product": name, "size": size, "diameter_in": round(across, 1)})},
        grade=lambda _, result: [
            Check("right_product", named(result["product"], name, [item["name"] for item in items]), f"got {result['product']!r}"),
            Check("right_size", same(result["size"], size), f"got {result['size']!r}"),
            Check("right_measurement", near(result["diameter_in"], across, 0.11), f"got {result['diameter_in']!r}")])
