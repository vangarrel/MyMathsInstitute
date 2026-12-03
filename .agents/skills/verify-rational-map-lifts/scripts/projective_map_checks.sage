"""Reusable Sage helpers for auditing maps P^2 dashrightarrow P^2.

Load this file from Sage with:
    load(".../projective_map_checks.sage")
"""

from sage.all import matrix


def canonical_row_space(rows, field):
    """Return a basis-independent RREF key in a fixed ambient coefficient basis."""
    echelon = matrix(field, rows).echelon_form()
    return tuple(tuple(row) for row in echelon.rows() if not row.is_zero())


def linear_combination(coefficients, forms):
    """Form a linear combination in the common polynomial parent."""
    parent = forms[0].parent()
    return sum(
        (parent.base_ring()(coefficients[i]) * forms[i] for i in range(len(forms))),
        parent.zero(),
    )


def pencil_generators(forms, target):
    """Pull back two independent target equations. Their pullbacks may be dependent."""
    field = forms[0].parent().base_ring()
    target = tuple(field(value) for value in target)
    if not any(target):
        raise ValueError("The zero vector is not a projective target")
    kernel_rows = matrix(field, [target]).right_kernel().basis_matrix().rows()
    return tuple(linear_combination(row, forms) for row in kernel_rows)


def projective_scheme(forms, projective_space):
    """Create the projective subscheme cut out by homogeneous forms."""
    coordinate_ring = projective_space.coordinate_ring()
    return projective_space.subscheme([coordinate_ring(form) for form in forms])


def scheme_support_summary(forms, projective_space):
    """Return dimension, component count, and geometric support count.

    For finite support the sum of separable residue degrees counts geometric
    points. Return None when those degrees cannot be inferred from the degrees
    of the components and the base field.
    The empty projective scheme has dimension -1 by convention and degree zero.
    Positive-dimensional schemes use None for the two finite counts.
    """
    scheme = projective_scheme(forms, projective_space)
    dimension = int(scheme.dimension())
    if dimension < 0:
        return {
            "scheme": scheme,
            "dimension": -1,
            "components": 0,
            "geometric_points": 0,
            "degree": 0,
        }
    if dimension > 0:
        return {
            "scheme": scheme,
            "dimension": dimension,
            "components": None,
            "geometric_points": None,
            "degree": int(scheme.degree()),
        }
    components = scheme.irreducible_components()
    residue_degrees = [int(component.degree()) for component in components]
    geometric_points = sum(residue_degrees)
    field = projective_space.base_ring()
    characteristic = field.characteristic()
    if characteristic and any(d % characteristic == 0 for d in residue_degrees):
        # Inseparable degrees are powers of the characteristic.
        try:
            perfect = field.is_perfect()
        except NotImplementedError:
            perfect = False
        if not perfect:
            geometric_points = None
    return {
        "scheme": scheme,
        "dimension": dimension,
        "components": len(components),
        "geometric_points": geometric_points,
        "degree": int(scheme.degree()),
    }


def rational_point_set(forms, projective_space):
    """Return the rational points of a projective base locus."""
    scheme = projective_scheme(forms, projective_space)
    return {tuple(point) for point in scheme.rational_points()}


def projective_residual_fibre_ideal(forms, target):
    """Return the ideal of the fibre closure for the displayed forms' domain."""
    ring = forms[0].parent()
    pencil = ring.ideal(pencil_generators(forms, target))
    base = ring.ideal(forms)
    residual, _ = pencil.saturation(base)
    projective_residual, _ = residual.saturation(ring.ideal(ring.gens()))
    return projective_residual


def target_is_in_geometric_image(forms, target):
    """Test whether a fixed target has a geometric preimage off the base locus."""
    return not projective_residual_fibre_ideal(forms, target).is_one()


def rational_surjectivity_report(forms, source_projective_space):
    """Test all rational targets over the base field by rational point sets."""
    field = forms[0].parent().base_ring()
    target_space = source_projective_space
    base_points = rational_point_set(forms, source_projective_space)
    missing = []
    for target in target_space.rational_points():
        pencil_points = rational_point_set(
            pencil_generators(forms, tuple(target)), source_projective_space
        )
        if not base_points.issubset(pencil_points):
            raise AssertionError("The pencil base locus must contain the plane base locus")
        if pencil_points == base_points:
            missing.append(tuple(field(value) for value in target))
    return {
        "base_points": base_points,
        "missing_targets": missing,
        "surjective_on_rational_points": not missing,
    }
