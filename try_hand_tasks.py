try:
    from mediapipe.tasks.python.vision import hand_landmarker
    print('hand_landmarker module:', hand_landmarker)
    print('attrs:', dir(hand_landmarker)[:200])
except Exception as e:
    print('Error importing hand_landmarker:', e)
    import traceback; traceback.print_exc()
