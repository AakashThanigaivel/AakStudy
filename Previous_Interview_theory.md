# Previous Interview - Theory

## 1. Interpreter vs. compiler in Python

### Simple answer

- **Compiler:** Converts the complete program before running it.
- **Interpreter:** Reads and runs the program one instruction at a time.

### How Python works

Python is called an interpreted language because the Python interpreter runs your code.

But Python also does a small compilation step first:

```text
.py file -> Python bytecode -> Python interpreter executes it
```

Example:

```python
print("Hello")
```

Python converts this code into bytecode and then executes the bytecode.