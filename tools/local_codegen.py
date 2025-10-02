# tools/local_codegen.py
def rule_based_code_generator(spec: str, language: str = "python") -> str:
    spec = spec.lower()
    if language.lower() == "python":
        if "add" in spec and "numbers" in spec:
            return """def add_numbers(a, b):
    \"\"\"Return the sum of a and b\"\"\"
    return a + b
"""
        elif "class" in spec:
            return """class GeneratedClass:
    def __init__(self):
        self.value = None
"""
        elif "crud" in spec:
            return """class CrudExample:
    def __init__(self):
        self.data = {}

    def create(self, key, value):
        self.data[key] = value

    def read(self, key):
        return self.data.get(key)

    def update(self, key, value):
        if key in self.data:
            self.data[key] = value

    def delete(self, key):
        if key in self.data:
            del self.data[key]
"""
        else:
            return f"# Auto-generated Python code for spec: {spec}\nprint('Hello World')\n"
    return f"// Unsupported language: {language}"
