import mediapipe as mp
import inspect
print('module:', mp)
print('__file__:', getattr(mp, '__file__', None))
print('available attrs (filtered):', [a for a in dir(mp) if 'sol' in a.lower() or 'hand' in a.lower() or 'solution' in a.lower()])
# Try to import solutions submodule
try:
    from mediapipe import solutions
    print('\nImported mediapipe.solutions ->', solutions)
    print('solutions attrs (filtered):', [a for a in dir(solutions) if 'hand' in a.lower() or 'hands' in a.lower() or 'solutions' in a.lower()])
except Exception as e:
    print('\nFailed to import mediapipe.solutions:', e)

# Print first 300 characters of __init__ for quick inspection
try:
    import inspect
    src = inspect.getsource(mp)
    print('\n__init__ source (first 300 chars):')
    print(src[:300])
except Exception as e:
    print('\nCould not get source:', e)
