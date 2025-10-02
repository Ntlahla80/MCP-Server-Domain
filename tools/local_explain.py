# tools/local_explain.py
import ast

def explain_with_ast(code: str, detail: str = "overview") -> str:
    try:
        tree = ast.parse(code)
    except Exception as e:
        return f"Could not parse code: {e}"

    explanation = []
    if detail == "overview":
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                explanation.append(f"Function `{node.name}` with {len(node.args.args)} parameter(s).")
            elif isinstance(node, ast.ClassDef):
                explanation.append(f"Class `{node.name}` with {len(node.body)} member(s).")
            elif isinstance(node, ast.Import):
                explanation.append(f"Imports: {', '.join(alias.name for alias in node.names)}")
            elif isinstance(node, ast.Assign):
                targets = ", ".join([ast.unparse(t) for t in node.targets])
                explanation.append(f"Assigns to {targets}.")
    else:  # line-by-line
        lines = code.splitlines()
        for i, line in enumerate(lines, start=1):
            explanation.append(f"Line {i}: {line.strip()}")
    return "\n".join(explanation)
