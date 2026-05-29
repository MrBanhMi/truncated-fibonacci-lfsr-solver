#!/usr/bin/env python3
"""
Function-first facade for high-bit truncated Fibonacci LFSR attacks.

Import this file from CTF scripts. The implementation is split across
scripts/solver/ so this facade can stay stable and easy to use.
"""

from types import SimpleNamespace

from sage.all import ZZ

from .solver.lattices import (
    build_known_modulus_lattice,
    build_unknown_modulus_lattice,
    collect_annihilating_polys_known_modulus,
    collect_annihilating_polys_unknown_modulus,
)
from .solver.modulus import (
    modulus_bounds,
    recover_modulus_from_known_characteristic,
    recover_modulus_from_resultants,
)
from .solver.params import (
    choose_and_report_lattice_parameters,
    choose_lattice_params,
    estimate_lattice_parameters,
    normalize_coeffs,
    normalize_outputs,
    prepare_outputs,
    resolve_known_modulus,
    validate_basic_parameters,
    validate_known_modulus_bits,
    validate_truncated_outputs,
    warn_about_output_count,
)
from .solver.polynomials import (
    characteristic_coeffs_to_feedback_coeffs,
    characteristic_coeffs_to_string,
    characteristic_to_feedback_coeffs,
    eta_to_poly_ZZ,
    feedback_coeffs_to_characteristic_coeffs,
    feedback_coeffs_to_characteristic_poly_ZZ,
    recover_characteristic_poly_composite,
    recover_characteristic_poly_prime,
    recover_characteristic_poly_prime_power,
)
from .solver.reduction import reduce_basis, run_flatter
from .solver.state import (
    build_kannan_lattice,
    build_q_vectors,
    generate_sequence,
    recover_full_observed_sequence,
    rewind_sequence,
    truncate_high_bits,
    verify_full_sequence,
    verify_initial_state,
)
from .solver.utils import (
    call_with_optional_output,
    factorization_to_modulus,
    format_factorization,
    normalize_factorization,
    parse_factorization,
    parse_int,
    read_ints,
    write_json,
)


def solve_case_i(args, ys, modulus, coeffs):
    if len(coeffs) != args.n:
        raise ValueError(f"Expected {args.n} feedback coefficients, got {len(coeffs)}.")

    full_values = recover_full_observed_sequence(
        coeffs, modulus, ys, args.ell, args.d, args.reduction,
        args.bkz_block, bkz_timeout=args.bkz_timeout
    )

    if args.start_index == 0:
        initial_state = full_values[:args.n]
    else:
        seq_with_prefix = rewind_sequence(full_values, coeffs, modulus, args.n, args.start_index)
        initial_state = seq_with_prefix[:args.n]

    if not verify_initial_state(initial_state, full_values, args.start_index, coeffs, modulus):
        raise ValueError("Recovered initial state failed recurrence verification.")

    return {
        "case": "I",
        "modulus": modulus,
        "feedback_coefficients": coeffs,
        "characteristic_coefficients": feedback_coeffs_to_characteristic_coeffs(coeffs, modulus),
        "full_observed_sequence": full_values,
        "initial_state": initial_state,
        "initial_state_sum_mod_m": sum(initial_state) % modulus,
    }


def solve_case_ii(args, ys, modulus, r, t, factors=None):
    if len(ys) < r + t - 1:
        raise ValueError("Not enough outputs for Case II.")

    polys = collect_annihilating_polys_known_modulus(
        ys, modulus, args.ell, r, t, rows=args.poly_rows,
        reduction=args.reduction, block_size=args.bkz_block,
        bkz_timeout=args.bkz_timeout
    )

    if ZZ(modulus).is_prime():
        f = recover_characteristic_poly_prime(polys, modulus, args.n)
        coeffs = characteristic_to_feedback_coeffs(f, modulus, args.n)
        characteristic_polynomial = str(f)
    else:
        if ZZ(modulus) % 2 == 0:
            raise NotImplementedError("Only odd composite moduli are supported.")
        if factors is None:
            raise NotImplementedError("Composite Case II requires factors with the prime-power factorization.")

        char_coeffs = recover_characteristic_poly_composite(polys, factors, args.n)
        coeffs = characteristic_coeffs_to_feedback_coeffs(char_coeffs, modulus, args.n)
        characteristic_polynomial = characteristic_coeffs_to_string(char_coeffs, modulus)

    result = solve_case_i(args, ys, modulus, coeffs)
    result["case"] = "II"
    result["characteristic_polynomial"] = characteristic_polynomial
    if factors is not None:
        result["modulus_factorization"] = factors
    return result


def solve_case_iii(args, ys, r, t):
    if args.near_power is None:
        raise ValueError("Case III requires --near-power.")

    offset_bits = args.modulus_offset_bits if args.modulus_offset_bits is not None else args.ell
    lower, upper = modulus_bounds(args.near_power, offset_bits, args.near_side)
    print(f"[*] Searching modulus in interval ({lower}, {upper})")

    if len(ys) < r + t - 1:
        raise ValueError("Not enough outputs for Case III.")

    polys = collect_annihilating_polys_unknown_modulus(
        ys, args.h, r, t, rows=args.poly_rows,
        reduction=args.reduction, block_size=args.bkz_block,
        bkz_timeout=args.bkz_timeout
    )
    candidates, resultant_gcd = recover_modulus_from_resultants(
        polys, args.n, lower, upper, max_resultants=args.max_resultants
    )

    last_error = None
    for modulus in candidates:
        print(f"[*] Trying modulus candidate: {modulus}")
        try:
            f = recover_characteristic_poly_prime(polys, modulus, args.n)
            coeffs = characteristic_to_feedback_coeffs(f, modulus, args.n)
            result = solve_case_i(args, ys, modulus, coeffs)
            result["case"] = "III"
            result["characteristic_polynomial"] = str(f)
            result["resultant_gcd_bits"] = ZZ(resultant_gcd).nbits()
            return result
        except Exception as exc:
            print(f"[!] Candidate failed: {exc}")
            last_error = exc

    raise ValueError(f"All modulus candidates failed. Last error: {last_error}")


def solve_case_iii_known_coeffs(args, ys, coeffs, r, t):
    if len(coeffs) != args.n:
        raise ValueError(f"Expected {args.n} feedback coefficients, got {len(coeffs)}.")
    if args.near_power is None:
        raise ValueError("Known-coefficient Case III requires --near-power.")

    offset_bits = args.modulus_offset_bits if args.modulus_offset_bits is not None else args.ell
    lower, upper = modulus_bounds(args.near_power, offset_bits, args.near_side)
    print(f"[*] Searching modulus in interval ({lower}, {upper})")

    if len(ys) < r + t - 1:
        raise ValueError("Not enough outputs for known-coefficient Case III.")

    polys = collect_annihilating_polys_unknown_modulus(
        ys, args.h, r, t, rows=args.poly_rows,
        reduction=args.reduction, block_size=args.bkz_block,
        bkz_timeout=args.bkz_timeout
    )
    candidates, resultant_gcd = recover_modulus_from_known_characteristic(
        polys, coeffs, lower, upper, max_resultants=args.max_resultants
    )

    last_error = None
    for modulus in candidates:
        print(f"[*] Trying modulus candidate: {modulus}")
        try:
            reduced_coeffs = [ZZ(c) % modulus for c in coeffs]
            result = solve_case_i(args, ys, modulus, reduced_coeffs)
            result["case"] = "III-known-coeffs"
            result["characteristic_polynomial"] = str(feedback_coeffs_to_characteristic_poly_ZZ(reduced_coeffs))
            result["resultant_gcd_bits"] = ZZ(resultant_gcd).nbits()
            return result
        except Exception as exc:
            print(f"[!] Candidate failed: {exc}")
            last_error = exc

    raise ValueError(f"All modulus candidates failed. Last error: {last_error}")


def make_solver_args(n, k, h, ell, d=64, reduction="bkz", bkz_block=20,
                     bkz_timeout=None, poly_rows=32, max_resultants=12,
                     start_index=0, near_power=None, near_side="below",
                     modulus_offset_bits=None):
    return SimpleNamespace(
        n=int(n),
        k=int(k),
        h=int(h),
        ell=int(ell),
        d=int(d),
        reduction=reduction,
        bkz_block=bkz_block if isinstance(bkz_block, str) else int(bkz_block),
        bkz_timeout=None if bkz_timeout is None else float(bkz_timeout),
        poly_rows=int(poly_rows),
        max_resultants=int(max_resultants),
        start_index=int(start_index),
        near_power=near_power,
        near_side=near_side,
        modulus_offset_bits=modulus_offset_bits,
    )


def solve_case_i_from_outputs(n, k, h, ell, outputs, modulus=None, coeffs=None,
                              factors=None, start_index=0, d=64,
                              bkz_block=20, verbose=True, reduction="bkz",
                              bkz_timeout=None):
    ys = prepare_outputs(n, k, h, ell, outputs, verbose=verbose)
    modulus, factors = resolve_known_modulus(modulus, factors, k=k, verbose=verbose)
    coeffs = normalize_coeffs(coeffs)
    if coeffs is None:
        raise ValueError("Case I requires feedback coefficients.")

    args = make_solver_args(
        n, k, h, ell,
        d=d,
        reduction=reduction,
        bkz_block=bkz_block,
        bkz_timeout=bkz_timeout,
        start_index=start_index,
    )
    result = call_with_optional_output(solve_case_i, verbose, args, ys, modulus, coeffs)
    if factors is not None:
        result["modulus_factorization"] = factors
    return result


def solve_case_ii_from_outputs(n, k, h, ell, outputs, modulus=None, factors=None,
                               r=None, t=None, margin=0, d=64,
                               bkz_block=20, poly_rows=32, start_index=0,
                               verbose=True, reduction="bkz",
                               bkz_timeout=None):
    ys = prepare_outputs(n, k, h, ell, outputs, verbose=verbose)
    modulus, factors = resolve_known_modulus(modulus, factors, k=k, verbose=verbose)
    params = choose_and_report_lattice_parameters(
        n, k, h, ys, r=r, t=t, margin=margin, verbose=verbose
    )

    args = make_solver_args(
        n, k, h, ell,
        d=d,
        reduction=reduction,
        bkz_block=bkz_block,
        bkz_timeout=bkz_timeout,
        poly_rows=poly_rows,
        start_index=start_index,
    )
    result = call_with_optional_output(
        solve_case_ii, verbose, args, ys, modulus, params["r"], params["t"], factors=factors
    )
    result["lattice_parameters"] = params
    return result


def solve_case_iii_from_outputs(n, k, h, ell, outputs, near_power,
                                near_side="below", modulus_offset_bits=None,
                                r=None, t=None, margin=0, start_index=0,
                                d=64, bkz_block=20, poly_rows=32,
                                max_resultants=12, verbose=True,
                                reduction="bkz", bkz_timeout=None):
    ys = prepare_outputs(n, k, h, ell, outputs, verbose=verbose)
    params = choose_and_report_lattice_parameters(
        n, k, h, ys, r=r, t=t, margin=margin, verbose=verbose
    )

    args = make_solver_args(
        n, k, h, ell,
        d=d,
        reduction=reduction,
        bkz_block=bkz_block,
        bkz_timeout=bkz_timeout,
        poly_rows=poly_rows,
        max_resultants=max_resultants,
        start_index=start_index,
        near_power=near_power,
        near_side=near_side,
        modulus_offset_bits=modulus_offset_bits,
    )
    result = call_with_optional_output(
        solve_case_iii, verbose, args, ys, params["r"], params["t"]
    )
    result["lattice_parameters"] = params
    return result


def solve_known_coeffs_unknown_modulus_from_outputs(n, k, h, ell, outputs,
                                                    coeffs, near_power,
                                                    near_side="below",
                                                    modulus_offset_bits=None,
                                                    r=None, t=None, margin=0,
                                                    start_index=0, d=64,
                                                    bkz_block=20, poly_rows=32,
                                                    max_resultants=12,
                                                    verbose=True,
                                                    reduction="bkz",
                                                    bkz_timeout=None):
    ys = prepare_outputs(n, k, h, ell, outputs, verbose=verbose)
    coeffs = normalize_coeffs(coeffs)
    params = choose_and_report_lattice_parameters(
        n, k, h, ys, r=r, t=t, margin=margin, verbose=verbose
    )

    args = make_solver_args(
        n, k, h, ell,
        d=d,
        reduction=reduction,
        bkz_block=bkz_block,
        bkz_timeout=bkz_timeout,
        poly_rows=poly_rows,
        max_resultants=max_resultants,
        start_index=start_index,
        near_power=near_power,
        near_side=near_side,
        modulus_offset_bits=modulus_offset_bits,
    )
    result = call_with_optional_output(
        solve_case_iii_known_coeffs, verbose, args, ys, coeffs, params["r"], params["t"]
    )
    result["lattice_parameters"] = params
    return result


def solve_auto_from_outputs(n, k, h, ell, outputs, modulus=None, factors=None,
                            coeffs=None, near_power=None, near_side="below",
                            modulus_offset_bits=None, r=None, t=None,
                            margin=0, start_index=0, d=64,
                            bkz_block=20, poly_rows=32, max_resultants=12,
                            verbose=True, reduction="bkz",
                            bkz_timeout=None):
    has_modulus = modulus is not None or factors is not None
    has_coeffs = coeffs is not None

    if has_modulus and has_coeffs:
        if verbose:
            print("[*] Selected Case I: modulus and feedback coefficients are known.")
        return solve_case_i_from_outputs(
            n, k, h, ell, outputs,
            modulus=modulus,
            factors=factors,
            coeffs=coeffs,
            start_index=start_index,
            d=d,
            reduction=reduction,
            bkz_block=bkz_block,
            bkz_timeout=bkz_timeout,
            verbose=verbose,
        )

    if has_modulus and not has_coeffs:
        if verbose:
            print("[*] Selected Case II: modulus is known, feedback coefficients are unknown.")
        return solve_case_ii_from_outputs(
            n, k, h, ell, outputs,
            modulus=modulus,
            factors=factors,
            r=r,
            t=t,
            margin=margin,
            start_index=start_index,
            d=d,
            reduction=reduction,
            bkz_block=bkz_block,
            bkz_timeout=bkz_timeout,
            poly_rows=poly_rows,
            verbose=verbose,
        )

    if not has_modulus and has_coeffs:
        if verbose:
            print("[*] Selected known-coefficient Case III: feedback coefficients are known, modulus is unknown.")
        return solve_known_coeffs_unknown_modulus_from_outputs(
            n, k, h, ell, outputs,
            coeffs=coeffs,
            near_power=near_power,
            near_side=near_side,
            modulus_offset_bits=modulus_offset_bits,
            r=r,
            t=t,
            margin=margin,
            start_index=start_index,
            d=d,
            reduction=reduction,
            bkz_block=bkz_block,
            bkz_timeout=bkz_timeout,
            poly_rows=poly_rows,
            max_resultants=max_resultants,
            verbose=verbose,
        )

    if near_power is None:
        raise ValueError("Case III requires near_power.")

    if verbose:
        print("[*] Selected Case III: modulus and feedback coefficients are unknown.")
    return solve_case_iii_from_outputs(
        n, k, h, ell, outputs,
        near_power=near_power,
        near_side=near_side,
        modulus_offset_bits=modulus_offset_bits,
        r=r,
        t=t,
        margin=margin,
        start_index=start_index,
        d=d,
        reduction=reduction,
        bkz_block=bkz_block,
        bkz_timeout=bkz_timeout,
        poly_rows=poly_rows,
        max_resultants=max_resultants,
        verbose=verbose,
    )


__all__ = [
    "build_kannan_lattice",
    "build_known_modulus_lattice",
    "build_q_vectors",
    "build_unknown_modulus_lattice",
    "choose_lattice_params",
    "estimate_lattice_parameters",
    "factorization_to_modulus",
    "feedback_coeffs_to_characteristic_coeffs",
    "format_factorization",
    "generate_sequence",
    "normalize_factorization",
    "parse_factorization",
    "parse_int",
    "read_ints",
    "reduce_basis",
    "run_flatter",
    "solve_auto_from_outputs",
    "solve_case_i_from_outputs",
    "solve_case_ii_from_outputs",
    "solve_case_iii_from_outputs",
    "solve_known_coeffs_unknown_modulus_from_outputs",
    "truncate_high_bits",
    "write_json",
]
