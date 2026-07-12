AMBULANCE_CENTER_X = 640

def decision(cx, cy, future):

    if future is None:
        return "LOW", "GO", "LOW"

    fx, fy = future

    forward = (fy > cy) and (20 < (fy - cy) < 150)

    moving_to_center = (
        (cx < AMBULANCE_CENTER_X and fx > cx) or
        (cx > AMBULANCE_CENTER_X and fx < cx)
    )

    if forward and moving_to_center and abs(fx-AMBULANCE_CENTER_X)<120:
        return "HIGH", "BRAKE", "HIGH"

    else:
        if cx < AMBULANCE_CENTER_X:
            action = "MOVE RIGHT"
        else:
            action = "MOVE LEFT"

        if abs(cx-AMBULANCE_CENTER_X)<150:
            return "MEDIUM", action, "MEDIUM"
        else:
            return "LOW", action, "LOW"