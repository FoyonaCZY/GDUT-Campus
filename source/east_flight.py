"""East Dining 2. Distances are measured on the circular walking line.
Coordinates are metres east and south. Ascending from the door toward
visitor right (north) means DECREASING plan angle. The wall centre is
fitted to CAD footprint 18. Tread dimensions are estimates from photos.
"""
import json
import math
from pathlib import Path

SPEC=json.loads(Path(__file__).with_name('east_flight.json').read_bytes())
CX,CY=SPEC['center']
R=SPEC['radius']
HALF=SPEC['halfWidth']
FOOT=SPEC['foot']
TOP=SPEC['floor']
RISE=(TOP-FOOT)/sum(SPEC['flights'])
RUN=SPEC['tread']
REST=SPEC['rest']
TOTAL=RUN*sum(SPEC['flights'])+REST*(len(SPEC['flights'])-1)
END=TOTAL+SPEC['arrival']

def theta(s):
    return SPEC['footAngle']-s/R

def xy(s,offset=0.):
    a=theta(s)
    return (CX+(R+offset)*math.cos(a),CY+(R+offset)*math.sin(a))

def arc(a,b,offset=0.):
    n=max(1,math.ceil(abs(b-a)/.28))
    return [xy(a+(b-a)*i/n,offset) for i in range(n+1)]

def steps():
    """Start/end stations and height at the low/high ends of the waist."""
    s=0.
    i=0
    for index,count in enumerate(SPEC['flights']):
        if index:
            yield s,s+REST,FOOT+i*RISE,FOOT+i*RISE
            s+=REST
        for _ in range(count):
            yield s,s+RUN,FOOT+i*RISE,FOOT+(i+1)*RISE
            s+=RUN
            i+=1

def start():
    # Point down a chord in the outer lane. A straight keyboard approach
    # stays clear of the middle rail even without mouse steering.
    a=theta(TOTAL*.5)
    p=xy(0,1.52)
    return [round(p[0]-1.54*math.sin(a),4),round(p[1]+1.54*math.cos(a),4),
            FOOT,round(math.degrees(a),5),12.0]
