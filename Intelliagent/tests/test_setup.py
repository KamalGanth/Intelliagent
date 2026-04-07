import sys
print("Python version:", sys.version)

try:
    import anthropic
    print("✓ Anthropic installed")
except:
    print("✗ Anthropic not installed")

try:
    import numpy
    print("✓ NumPy installed")
except:
    print("✗ NumPy not installed")

try:
    import networkx
    print("✓ NetworkX installed")
except:
    print("✗ NetworkX not installed")

try:
    from core.config import IntelliAgentConfig
    print("✓ Config module working")
except Exception as e:
    print(f"✗ Config error: {e}")

print("\nSetup complete!")