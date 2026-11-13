from dataclasses import dataclass
from chempy import Substance, Reaction, balance_stoichiometry
from drafter import *
from bakery import assert_equal

set_website_title("Corgi Cafe")
set_site_information(
    author="Kendall Adams",
    description="Chemical Reactions Calculator",
    sources="Thanks to the Drafter docs",
    planning=["Adams_K CS1 Final Project 0_ Pick a Problem.docx", "AdamsK CS1 Final Project 1_ Design.pdf", "Code Integration Guidance.pdf" ],
    links=["https://github.com/your-username/your-repository"]
)
hide_debug_information()
set_website_framed(False)

@dataclass
class Compound:
    formula: str
    enthalpy: float
    coefficient: int
    mass_rxn: float


@dataclass
class State:
    equation: str
    reactants: list[Compound]
    products: list[Compound]
    limiting_reactant: str
    heat_of_reaction: float
    theoretical_yield: float
    actual_yield: float
    percent_yield: float
    reaction_type: str

initial_state = State(
    "",
    [],
    [],
    "",
    0.0,
    0.0,
    0.0,
    0.0,
    ""
)
def balance_reaction(state: State) -> State:
    """
    Balances a chemical reaction using Chempy's balance_stoichiometry
    function and updates the coefficients of each compound.
    Args:
        state (State): State containing the reactants and products.
    Returns:
        State: Updated state containing the balanced coefficients.
    """
    balanced_reactants, balanced_products = balance_stoichiometry(
        [compound.formula for compound in state.reactants],
        [compound.formula for compound in state.products],
        underdetermined=True
    )

    for compound in state.reactants:
        compound.coefficient = int(balanced_reactants[compound.formula])

    for compound in state.products:
        compound.coefficient = int(balanced_products[compound.formula])

    return state

def separate_reaction(equation: str):
    """
    Separates a chemical equation into lists of reactant and product
    formulas. Removes spaces and any coefficients entered before
    the compound formulas.

    Args:
        equation (str): The chemical equation entered by the user.
    Returns:
        reactants, products: A list of reactant formulas and a list of product formulas.
    Raises:
        ValueError: If the equation does not contain exactly one arrow
        or is missing reactants or products.
    """
    reaction = Reaction.from_string(equation)
    left_side, right_side = equation.split("->")

    reactants = [
        item.strip().split()[-1]
        for item in left_side.split("+")
    ]

    products = [
        item.strip().split()[-1]
        for item in right_side.split("+")
    ]    

    if not reactants or not products:
        raise ValueError("Enter reactants and products")

    return reactants, products

def get_molar_mass(formula: str) -> float:
    """
    Finds the molar mass of a chemical compound using Chempy's
    Substance.from_formula function.
    Args:
        formula (str): The chemical formula of the compound.
    Returns:
        float: The molar mass of the compound in grams per mole.
    """

    compound = Substance.from_formula(formula)

    return compound.mass

def find_limiting_reactant(state: State) -> State:
    """
    Determines the limiting reactant by calculating the available
    moles of each reactant and dividing by its balanced coefficient.
    The reactant with the smallest result is the limiting reactant.
    Args:
        state (State): State containing reactant masses and coefficients.
    Returns:
        State: Updated state containing the limiting reactant's formula.
    """
    possible_yields = []
    for compound in state.reactants:
        moles = compound.mass_rxn / get_molar_mass(compound.formula)
        possible_yields.append(moles / compound.coefficient)
    smallest = min(possible_yields)
    index = possible_yields.index(smallest)
    state.limiting_reactant = state.reactants[index].formula
    return state

def calculate_theoretical_yield(state: State) -> State:
    """
    Calculates the theoretical yield of the first product using the
    limiting reactant, balanced coefficients, and molar masses.
    Args:
        state (State): State containing reactant information, product
        information, and the limiting reactant.
    Returns:
        State: Updated state containing the theoretical yield in grams.
    """

    limiting_extent = 0

    for compound in state.reactants:

        if compound.formula == state.limiting_reactant:

            molar_mass = get_molar_mass(compound.formula)

            moles = compound.mass_rxn / molar_mass

            limiting_extent = moles / compound.coefficient

    # Calculate the theoretical mass of the first product
    product = state.products[0]

    product_moles = limiting_extent * product.coefficient

    product_mass = product_moles * get_molar_mass(product.formula)

    state.theoretical_yield = product_mass

    return state

def calculate_percent_yield(state: State) -> State:
    """
    Calculates the percent yield by dividing the actual yield by the
    theoretical yield and multiplying the result by 100. If the
    theoretical yield is zero, the percent yield is set to zero.
    Args:
        state (State): State containing the actual and theoretical yields.
    Returns:
        State: Updated state containing the percent yield.
    """
    if state.theoretical_yield == 0:
        state.percent_yield = 0

    else:
        state.percent_yield = (
            state.actual_yield / state.theoretical_yield
        ) * 100

    return state

def calculate_heat(state: State) -> State:
    """
    Calculates the heat of reaction by subtracting the total enthalpy
    of the reactants from the total enthalpy of the products. Classifies
    the reaction as endothermic, exothermic, or having no net heat change.
    Args:
        state (State): State containing compound enthalpies and
        balanced coefficients.
    Returns:
        State: Updated state containing the heat of reaction and
        reaction type.
    """
    reactant_heat = 0
    product_heat = 0

    for compound in state.reactants:

        reactant_heat += (
            compound.coefficient * compound.enthalpy
        )

    for compound in state.products:

        product_heat += (
            compound.coefficient * compound.enthalpy
        )

    state.heat_of_reaction = product_heat - reactant_heat
    if state.heat_of_reaction > 0:
        state.reaction_type = "Endothermic"
    elif state.heat_of_reaction < 0:
        state.reaction_type = "Exothermic"
    else:
        state.reaction_type = "No net heat change"
    return state

@route
def index(state: State) -> Page:
    """
    Creates the homepage of the chemistry reaction calculator.
    Introduces the website and provides a button to begin entering
    a chemical reaction.

    Args:
        state (State): The current application state.

    Returns:
        Page: The homepage of the website.
    """
    return Page(
        state,
        [
            Header("Chemistry Reaction Calculator"),
            Text("Calculate the limiting reactant, theoretical yield, percent yield and heat of reaction."),
            Button("Start", reaction_page)
        ]
    )
    
@route
def reaction_page(state: State) -> Page:
    """
    Creates the reaction input page where the user enters an
    unbalanced chemical equation.
    Args:
        state (State): The current application state.
    Returns:
        Page: A page containing a text box for entering a reaction
        and a button to continue.
    """
    return Page(
        state,
        [
            Header("Enter Your Reaction"),
            Text(
                "Enter your chemical equation:"
                "Seperate compounds using + and use -> for the arrow. Put a space bewtween the coefficent and the compound"),
            TextBox("reaction", state.equation),
            Button("Continue", reactants_page)
        ]
    )
@route
def reactants_page(state: State, reaction: str) -> Page:
    state.equation = reaction
    """
    Separates the entered chemical equation into reactants and
    products, creates Compound objects, balances the reaction,
    and displays the balanced equation. Allows the user to enter
    the starting masses and enthalpies of the reactants.
    Args:
        state (State): The current application state.
        reaction (str): The chemical equation entered by the user.
    Returns:
        Page: A page displaying the balanced reaction and input
        boxes for reactant masses and enthalpies.
    """

    # Separate the reactants and products

    reactant_formulas, product_formulas = separate_reaction(reaction)

    state.reactants = []
    state.products = []

    # Create Compound objects for reactants

    for formula in reactant_formulas:
        state.reactants.append(
            Compound(formula, 0.0, 0, 0.0)
        )

    # Create Compound objects for products

    for formula in product_formulas:
        state.products.append(
            Compound(formula, 0.0, 0, 0.0)
        )

    # Balance the reaction

    state = balance_reaction(state)

    contents = [
        Header("Reactants"),
        Text("Your balanced reaction is:")
    ]
    equation = ""
    for compound in state.reactants:
        equation += str(compound.coefficient) + " " + compound.formula + " + "
    equation = equation[:-3]
    equation += " -> "
    for compound in state.products:
        equation += str(compound.coefficient) + " " + compound.formula + " + "
    equation = equation[:-3]
    contents.append(Text(equation))
    contents.append(
        Text("Enter starting masses in grams, separated by commas:")
    )
    contents.append(
        Text("Order: " + ", ".join(reactant_formulas))
    )
    contents.append(TextBox("reactant_masses"))
    contents.append(
        Text("Enter enthalpies of formation in kJ/mol, separated by commas:")
    )
    contents.append(TextBox("reactant_enthalpies"))
    contents.append(
        Button("Continue", products_page)
    )
    return Page(state, contents)

@route
def return_to_products(state: State) -> Page:
    """
    Creates the products input page so the user can enter the
    actual product masses and enthalpies of formation.
    Args:
        state (State): The current application state containing
        the product compounds.
    Returns:
        Page: A page containing input boxes for product masses
        and enthalpies.
    """
    contents = [
        Header("Products"),
        Text("Enter the actual masses of your products in grams:"),
        Text("Order: " + ", ".join(
            compound.formula for compound in state.products
        )),
        TextBox("product_masses"),
        Text("Enter enthalpies of formation in kJ/mol, separated by commas:"),
        TextBox("product_enthalpies"),
        Button("Calculate", calculations_page)
    ]

    return Page(state, contents)

@route
def products_page(
    state: State,
    reactant_masses: str,
    reactant_enthalpies: str
) -> Page:
    """
    Checks and saves the reactant masses and enthalpies entered
    by the user. Checks that the number of values matches the
    number of reactants and that the masses are not negative.
    Displays the products input page when the information is valid.

    Args:
        state (State): The current application state.
        reactant_masses (str): Comma-separated starting masses
        of the reactants in grams.
        reactant_enthalpies (str): Comma-separated enthalpies
        of formation for the reactants in kJ/mol.

    Returns:
        Page: A page displaying product input boxes or an error
        message if the reactant information is invalid.
    """
    
    masses = reactant_masses.split(",")
    enthalpies = reactant_enthalpies.split(",")
    if len(masses) != len(state.reactants):
        return Page(state, [
            Header("Invalid Input"),
            Text("Please enter one mass for each reactant."),
            Button("Back", reactants_page)
        ])

    elif len(enthalpies) != len(state.reactants):
        return Page(state, [
            Header("Invalid Input"),
            Text("Please enter one enthalpy for each reactant."),
            Button("Back", return_to_products)
        ])
    else:
        for i in range(len(state.reactants)):
            state.reactants[i].mass_rxn = float(masses[i].strip())
            state.reactants[i].enthalpy = float(enthalpies[i].strip())
            if state.reactants[i].mass_rxn < 0:
                return Page(state, [
                    Header("Invalid Input"),
                    Text("Masses cannot be negative."),
                    Button("Back", reactants_page)
                ]) 
    contents = [
        Header("Products"),
        Text("Enter the actual masses of your products in grams:"),
        Text("Order: " + ", ".join(compound.formula for compound in state.products)),
        TextBox("product_masses"),
        Text("Enter enthalpies of formation in kJ/mol, separated by commas:"),
        TextBox("product_enthalpies"),
        Button("Calculate", calculations_page)
    ]
    return Page(state, contents)

@route
def calculations_page(
    state: State,
    product_masses: str,
    product_enthalpies: str
) -> Page:
    """
    Checks and saves the product masses and enthalpies entered
    by the user. Calculates the limiting reactant, theoretical
    yield, percent yield, and heat of reaction.

    Args:
        state (State): The current application state.
        product_masses (str): Comma-separated actual product
        masses in grams.
        product_enthalpies (str): Comma-separated enthalpies
        of formation for the products in kJ/mol.

    Returns:
        Page: A page confirming that the calculations are complete
        or displaying an error message if the input is invalid.
    """
    masses = product_masses.split(",")
    enthalpies = product_enthalpies.split(",")

    # Check that the user entered one value for each product
    if len(masses) != len(state.products):
        return Page(state, [Text("Please enter one mass for each product."),
                            Button("Back", products_page)])

    elif len(enthalpies) != len(state.products):
        return Page(state, [Text("Please enter one enthalpy for each product."),
                            Button("Back", products_page)])

    # Save the product information
    else:     
        for i in range(len(state.products)):
            state.products[i].mass_rxn = float(masses[i].strip())
            state.products[i].enthalpy = float(enthalpies[i].strip())
            if state.products[i].mass_rxn < 0:
               return Page(state, [
                    Header("Invalid Input"),
                    Text("Masses cannot be negative."),
                    Button("Back", products_page)
                ])
    # For now, use the first product as the product whose yield is calculated
    state.actual_yield = state.products[0].mass_rxn

    state = find_limiting_reactant(state)
    state = calculate_theoretical_yield(state)
    state = calculate_percent_yield(state)
    state = calculate_heat(state)

    return Page(
        state,
        [
            Header("Calculations Complete"),
            Button("View Results", results_page)
        ]
    )

@route
def results_page(state: State) -> Page:
    """
    Displays the calculated results of the chemical reaction,
    including the limiting reactant, theoretical yield, percent
    yield, heat of reaction, and reaction type.

    Args:
        state (State): The current application state containing
        the completed calculations.

    Returns:
        Page: A page displaying the reaction calculation results.
    """
    return Page(
        state,
        [
            Header("Reaction Results"),

            Text("Limiting Reactant:"),
            Text(state.limiting_reactant),

            Text("Theoretical Yield:"),
            Text(str(state.theoretical_yield)+ "g"),

            Text("Percent Yield:"),
            Text(str(state.percent_yield) +"%"),

            Text("Heat of Reaction:"),
            Text(str(state.heat_of_reaction) + "kJ"),

            Text("Reaction Type:"),
            Text(state.reaction_type),

            Button("Explanation", explanation_page)
        ]
    )

@route
def explanation_page(state: State) -> Page:
    """
    Creates a page explaining the meaning of the calculated
    chemistry results. Provides a button that allows the user
    to restart the calculator and enter a new reaction.

    Args:
        state (State): The current application state.

    Returns:
        Page: A page explaining the reaction calculations.
    """
    return Page(
        state,
        [
            Header("Explanation"),
            Text("The limiting reactant is the reactant that runs out first."),
            Text("The theoretical yield is the maximum amount of product that can be produced."),
            Text("Percent yield compares the actual yield to the theoretical yield."),
            Text("Heat of reaction compares the enthalpy of the products to the enthalpy of the reactants."),
            Text("A positive heat of reaction means the reaction is endothermic. A negative heat of reaction means it is exothermic."),
            Button("Start Over", index)
        ]
    )

# Test separate_reaction()
assert_equal(
    separate_reaction("H2 + O2 -> H2O"),
    (["H2", "O2"], ["H2O"])
)

assert_equal(
    separate_reaction("2 H2 + O2 -> 2 H2O"),
    (["H2", "O2"], ["H2O"])
)

assert_equal(
    separate_reaction("N2 + 3 H2 -> 2 NH3"),
    (["N2", "H2"], ["NH3"])
)

# Test get_molar_mass()
assert_equal(get_molar_mass("H2O") > 0, True)
assert_equal(get_molar_mass("CO2") > 0, True)
assert_equal(get_molar_mass("O2") > 0, True)


# Test calculate_percent_yield()
state = State("", [], [], "", 0, 10, 5, 0, "")
calculate_percent_yield(state)
assert_equal(state.percent_yield, 50.0)

state = State("", [], [], "", 0, 10, 10, 0, "")
calculate_percent_yield(state)
assert_equal(state.percent_yield, 100.0)

state = State("", [], [], "", 0, 0, 5, 0, "")
calculate_percent_yield(state)
assert_equal(state.percent_yield, 0)

# Test balance_reaction()
state = State("", [
    Compound("H2", 0, 0, 0),
    Compound("O2", 0, 0, 0)
], [
    Compound("H2O", 0, 0, 0)
], "", 0, 0, 0, 0, "")

balance_reaction(state)

assert_equal(state.reactants[0].coefficient, 2)
assert_equal(state.reactants[1].coefficient, 1)
assert_equal(state.products[0].coefficient, 2)

# Test index()
state = State("", [], [], "", 0, 0, 0, 0, "")
assert_equal(index(state) is not None, True)

# Test reaction_page()
assert_equal(reaction_page(state) is not None, True)

# Test reactants_page()
result = reactants_page(state, "H2 + O2 -> H2O")
assert_equal(len(state.reactants), 2)
assert_equal(len(state.products), 1)
assert_equal(result is not None, True)


start_server(initial_state)
