from sympy import symbols, Eq, solve, lambdify
import numpy as np

def log_usage(func):
    def wrapper(*args, **kwargs):
        # args[0] is the self reference to the class instance
        args[0].log_method_usage(func.__name__)
        return func(*args, **kwargs)
    return wrapper
class Formulas:
    used_methods = set()

    def _determine_unknown_and_known_values(self, **kwargs):
        sym_map = {key: symbols(key) for key in kwargs.keys()}
        unknown = None
        known_values = {}
        for key, value in kwargs.items():
            if value is None:
                if unknown is not None:
                    raise ValueError("one variable should be None")
                unknown = sym_map[key]
            else:
                known_values[sym_map[key]] = value

        # Check if no variable or more than one variable is set as unknown
        if unknown is None:
            raise ValueError("one variable should be None")
        if len(kwargs) - len(known_values) > 1:
            raise ValueError("inputs needed were not initialized")
        return unknown, known_values

    @classmethod
    def log_method_usage(cls, method_name):
        if method_name not in cls.used_methods:
            cls.used_methods.add(method_name)
            print(cls.used_methods)

    @log_usage
    def eccentricity_function(self, r_a = None, r_p = None, e = None):
        unknown, known = self._determine_unknown_and_known_values(r_a=r_a, r_p=r_p, e=e)

        formula = Eq(e, (r_a - r_p)/ (r_a+r_p))

        solved_expr = solve(formula,)

        # return sp.solve(formula, sp.symbols(unknown))

    # @log_usage
    # def velocity_circular(self, unknown):
    #     """ velocity of the orbit if the radius given
    #         is constant and the mu is given"""
    #     v, mu, r = sp.symbols('v mu r')
    #     formula = sp.Eq(v, np.sqrt(mu)/r)
    #     return sp.solve(formula, sp.symbols(unknown))



#%%
