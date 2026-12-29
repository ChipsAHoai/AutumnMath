from . import arithmetic, fraction, alg, mix, multi_alg, hard_alg, line_eq, proportion, units, chain, geometry, parens, decimal_multi_div, slope, ruler, cm_ruler
from . import common_multiples, convert, percent, visuals

registry = {
    "lcm": common_multiples.lcm,
    "gcf": common_multiples.gcf,
    "percent": percent.generate,
    "convert": convert.generate,
    "+": arithmetic.plus,
    "-": arithmetic.minus,
    "x": arithmetic.times,
    "*": arithmetic.times,
    "÷": arithmetic.divide,
    "fraction": fraction.generate,
    "alg": alg.generate,
    "mix": mix.generate,
    "multi_alg": multi_alg.generate,
    "hard_alg": hard_alg.generate,
    "line_eq": line_eq.generate,
    "proportion": proportion.generate,
    "unit": units.generate,
    "chain": chain.generate,
    "geometry": geometry.generate,
    "parens": parens.generate,
    "decimal_multi_div": decimal_multi_div.generate,
    "slope": slope.generate,
    "ruler": ruler.generate,
    "cm_ruler": cm_ruler.generate,
}
