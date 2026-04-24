class CocktailError(Exception):
    pass

class CocktailNotFoundError(CocktailError):
    def __init__(self, cocktail_name):
        self.cocktail_name = cocktail_name 
        super().__init__(f"cocktail not found: {cocktail_name}")

class DuplicateCocktailError(CocktailError):
    def __init__(self, cocktail_name):
        self.cocktail_name = cocktail_name 
        super().__init__(f"Cocktail already exists: {cocktail_name}")

class InvalidServingsError(CocktailError):
    def __init__(self, servings):
        self.servings = servings
        error_text = f"invalid servings: {servings}. must be positive"
        super().__init__(error_text)

class MissingStockError(CocktailError):
    def __init__(self, cocktail_name, missing):
        self.cocktail_name = cocktail_name
        self.missing = missing
        super().__init__(f"cannot make {cocktail_name}: missing {missing}")

class CocktailMenu:
    def __init__(self):
        self.cocktails = {}
    def add_cocktail(self, name, servings, ingredients):
        if name in self.cocktails:
            raise DuplicateCocktailError(name)
        if servings <= 0:
            raise InvalidServingsError(servings)
        self.cocktails[name] = {
            "servings": servings,
            "ingredients": ingredients
        }
    def scale_cocktail(self, name, desired_servings):
        if desired_servings <= 0:
            raise InvalidServingsError(desired_servings)
        try:
            cocktail = self.cocktails[name]
        except KeyError:
            raise CocktailNotFoundError(name) from None
        base_servings = cocktail["servings"]
        scale_factor = desired_servings / base_servings
        scaled_ingredients = {}
        for ingredient, amount in cocktail["ingredients"].items():
            scaled_amount = round(amount * scale_factor, 2)
            scaled_ingredients[ingredient] = scaled_amount
        return scaled_ingredients
    def check_stock(self, name, bar_stock):
        try:
            cocktail = self.cocktails[name]
        except KeyError:
            raise CocktailNotFoundError(name) from None
        missing = {}
        for ingredient, required_amount in cocktail["ingredients"].items():
            available_amount = bar_stock.get(ingredient, 0)
            if available_amount < required_amount:
                shortage = round(required_amount - available_amount, 2)
                missing[ingredient] = shortage
        if missing:
            raise MissingStockError(name, missing)
        return True
menu = CocktailMenu()

menu.add_cocktail("Mojito", 2, {"rum": 3.0, "lime": 2.0, "mint": 1.0, "sugar": 0.5})
menu.add_cocktail("Margarita", 3, {"tequila": 4.5, "lime": 3.0, "salt": 0.75})

scaled = menu.scale_cocktail("Mojito", 6)
print(f"mojito for 6: {scaled}")

scaled = menu.scale_cocktail("Margarita", 1)
print(f"margarita for 1: {scaled}")

bar = {"rum": 3.0, "lime": 0.5, "mint": 1.0, "sugar": 0.5}
try:
    menu.check_stock("Mojito", bar)
except CocktailError as e:
    print(e)

bar2 = {"tequila": 10.0, "lime": 5.0, "salt": 2.0}
result = menu.check_stock("Margarita", bar2)
print(f"can make margarita: {result}")

tests = [
    lambda: menu.add_cocktail("Mojito", 2, {"rum": 1.0}),
    lambda: menu.scale_cocktail("Daiquiri", 4),
    lambda: menu.scale_cocktail("Mojito", -2),
]

for test in tests:
    try:
        test()
    except CocktailError as e:
        print(e)
