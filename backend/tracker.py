from scipy.spatial.distance import cdist
import numpy as np

tracks = {}
next_id = 0

def assign_tracks(detections, max_dist=80):
    global next_id, tracks

    if len(detections) == 0:
        return {}

    assigned = {}

    if len(tracks) == 0:
        for cx,cy in detections:
            tracks[next_id] = (cx,cy)
            assigned[next_id] = (cx,cy)
            next_id += 1
        return assigned

    prev_ids = list(tracks.keys())
    prev_pts = np.array([tracks[i] for i in prev_ids])
    curr_pts = np.array(detections).reshape(-1,2)

    D = cdist(prev_pts, curr_pts)
    used=set()

    for r,pid in enumerate(prev_ids):
        c = D[r].argmin()
        if D[r,c]<max_dist and c not in used:
            assigned[pid]=tuple(curr_pts[c])
            used.add(c)

    for i,(cx,cy) in enumerate(detections):
        if i not in used:
            tracks[next_id]=(cx,cy)
            assigned[next_id]=(cx,cy)
            next_id+=1

    for k,v in assigned.items():
        tracks[k]=v

    return assigned