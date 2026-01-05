import os, mediapipe
root = os.path.dirname(mediapipe.__file__)
print('root:', root)
for name in os.listdir(root):
    path = os.path.join(root, name)
    if os.path.isdir(path):
        print('\nDIR', name)
        print(os.listdir(path)[:50])
    else:
        print('\nFILE', name)