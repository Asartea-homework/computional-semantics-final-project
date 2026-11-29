import subprocess
import tempfile
from pathlib import Path

VAMPIRE = Path("vampire")


def interpret_result(output: str):
    if "SZS status ContradictoryAxioms" in output:
        return "contradictory"
    elif "SZS status Theorem" in output:
        return "entails"
    elif "SZS status CounterSatisfiable" in output:
        return "consistent"


def check_consistent(background_info: str, new_info: str):
    contradiction = """
        fof(contradiction, conjecture, false).
        """

    new_info = f"""
    fof(new_info, axiom, {new_info})."""

    problem = background_info + new_info + contradiction

    return run_vampire(problem, timeout=5)


def check_entails(background_info: str, new_info: str):
    entails = f"""
    fof(entails, conjecture, {new_info}).
    """

    problem = background_info + entails

    return run_vampire(problem, timeout=5)


def run_vampire(problem: str, timeout: int = 5):

    with tempfile.NamedTemporaryFile(mode="w", suffix=".p", delete=False) as file:
        file.write(problem)
        file.flush()
        filename = file.name

    try:
        result = subprocess.run(
            [
                str(VAMPIRE.resolve()),
                "--time_limit",
                str(timeout),
                "--input_syntax",
                "tptp",
                filename,
            ],
            capture_output=True,
            text=True,
            timeout=timeout + 2,
        )

        output = result.stdout + result.stderr

        vampire_result = interpret_result(output)

        return {
            "status": "okay",
            "output": vampire_result,
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "timeout",
            "output": None,
        }
    except Exception as e:
        return {
            "status": "error",
            "output": str(e),
        }
    finally:
        Path(filename).unlink(missing_ok=True)


def vampire(background_info: str, new_info: str):
    consistency_result = check_consistent(background_info, new_info)
    if consistency_result["status"] == "timeout":
        raise TimeoutError("Vampire timed out while checking consistency.")
    elif consistency_result["status"] == "error":
        raise RuntimeError(
            f"Vampire encountered an error: {consistency_result['output']}"
        )

    if consistency_result["output"] == "contradictory":
        return "contradictory"

    entailment_result = check_entails(background_info, new_info)
    if entailment_result["status"] == "timeout":
        raise TimeoutError("Vampire timed out while checking entailment.")
    elif entailment_result["status"] == "error":
        raise RuntimeError(
            f"Vampire encountered an error: {entailment_result['output']}"
        )
    elif entailment_result["output"] == "entails":
        return "entails"
    elif entailment_result["output"] == "consistent":
        return "consistent"
    else:
        raise RuntimeError(
            f"Unexpected output from Vampire: {entailment_result['output']}"
        )
