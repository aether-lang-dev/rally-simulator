"""Build the coupe's shell, steering rim and wheel meshes in car space."""
from math import cos, sin, exp, sqrt, pi
from pathlib import Path


class Surface:
    def __init__(self, name):
        self.path = Path('build/art', name+'.obj')
        self.faces = []
        self.points = {}

    def quad(self, *corners, reverse=False):
        a,b,c,d = [self.points.setdefault(p, len(self.points)+1) for p in corners]
        if reverse:
            b,d = d,b
        self.faces.extend([(a,b,c), (a,c,d)])

    def write(self):
        with self.path.open('w') as out:
            for x,y,z in self.points:
                out.write(f'v {x:.5f} {y:.5f} {z:.5f}\n')
            for a,b,c in self.faces:
                if len({a,b,c}) == 3:
                    out.write(f'f {a} {b} {c}\n')


def section(z, side):
    # Cross-section from centre stripe to sill, over each wheel arch.
    arch = min(abs(z+1.18), abs(z-1.34))
    bottom = .335+sqrt(max(0,.16-arch*arch)) if arch <= .40001 else .25
    # Roll the deck down over the tail panel and pull the corners inward.
    tail = max(0, z-1.62)/.18
    bend = 1-sqrt(max(0, 1-tail*tail))
    roof = .925+.02*z-.36*max(0,-z-.95)-.158*bend
    edge = side*(.855+.066*exp(-10*arch*arch)-.21*max(0,abs(z)-1.48)-.061*bend)
    return [(side*x,roof,z) for x in (0,.12,.30,.32,.38)] + [
        (edge*.78,roof-.004,z), (edge*.90,roof-.018,z),
        (edge*.96,roof-.043,z), (edge*.983,roof-.074,z),
        (edge*.991,roof-.109,z), (edge,bottom,z), (0,bottom,z)]


def shell():
    paint, ivory, orange = map(Surface, ('paint','ivory','orange'))
    stations = [-1.8,-1.74,-1.64,-1.58,-.78,-.74,.90,.94,1.74]
    stations.extend(1.62+.18*sin(i*pi/20) for i in range(1,11))
    for axle in (-1.18,1.34):
        stations.extend(axle+.4*cos(i*pi/24) for i in range(1,24))
    stations.sort()
    strip = [paint,ivory,paint,orange]+[paint]*7
    for side in (-1,1):
        for start,end in zip(stations,stations[1:]):
            a,b = section(start,side),section(end,side)
            for j,material in enumerate(strip):
                if j == 9 and -.74 < end < .95:
                    material = ivory
                material.quad(a[j],b[j],b[j+1],a[j+1],reverse=side<0)
        for end in (-1,1):
            a = section(end*1.8,side)
            base = a[-1][1]
            for j in range(len(a)-2):
                strip[j].quad(a[j],(a[j][0],base,a[j][2]),
                              (a[j+1][0],base,a[j][2]),a[j+1],reverse=side*end<0)
    # Crown the roof and taper the backlight towards the wing.
    rear = Surface('backlight')
    def pane(u, v):
        return (u*(.686-.116*v), .932+.516*v, 1.47-.583*v+.022*(1-u*u))
    for i in range(16):
        u = i/8-1
        rear.quad(pane(u,0),pane(u+.125,0),pane(u+.125,1),pane(u,1))
        for j in range(2):
            def roof(x,k):
                return (x*.616,1.445+.052*(1-x*x),-.39+1.30*k)
            paint.quad(roof(u,j/2),roof(u,(j+1)/2),
                       roof(u+.125,(j+1)/2),roof(u+.125,j/2))
    rear.write()
    glass = Surface('windows')
    for side in (-1,1):
        glass.quad((side*.696,.906,-.965),(side*.602,1.434,-.376),
                   (side*.586,1.434,.904),(side*.696,.906,1.42),reverse=side<0)
    glass.quad((-.69,.905,-.967),(-.661,1.433,-.375),
               (.661,1.433,-.375),(.69,.905,-.967))
    glass.write()
    # Apply the side graphics to the same wheel-arch profile as the body.
    for side in (-1,1):
        def decal(material, z, y, w, h, layer, skew=0):
            def corner(dz, dy):
                along = z+dz+skew*dy
                x = side*(.866+.0023*along-.030*(y+dy-.29)+layer)
                return x,y+dy,along
            material.quad(corner(-w/2,-h/2),corner(-w/2,h/2),
                          corner(w/2,h/2),corner(w/2,-h/2),reverse=side<0)
        decal(paint,.075,.331,1.62,.132,.006)
        decal(orange,.075,.416,1.62,.033,.008)
        decal(orange,.55,.58,.16,.33,.008,.52)
        decal(paint,.32,.58,.21,.33,.010,.52)
        decal(paint,-.22,.595,.35,.284,.006)
        decal(orange,-.22,.726,.35,.022,.008)
        for x,y,w,h in [(-.066,.676,.11,.029),(-.025,.631,.028,.075),
                        (-.066,.588,.11,.026),(-.107,.543,.028,.075),
                        (-.066,.50,.11,.027),(.072,.676,.11,.029),
                        (.108,.588,.03,.179)]:
            decal(ivory,-.22-side*x,y,w,h,.010)
        decal(paint,.105,.68,.104,.028,.006)
        decal(paint,.189,.599,.009,.38,.006)
    # No. 27 tail plate.
    for x,y,w,h in [(-.06,.72,.09,.018),(-.024,.692,.018,.055),(-.06,.665,.09,.018),
                    (-.096,.637,.018,.055),(-.06,.61,.09,.018),(.061,.72,.09,.018),(.097,.665,.018,.11)]:
        paint.quad((x-w/2,y-h/2,1.83),(x+w/2,y-h/2,1.83),
                   (x+w/2,y+h/2,1.83),(x-w/2,y+h/2,1.83))
    for surface in (paint,ivory,orange):
        surface.write()


def tyre_point(x,j,r=.32):
    return x,r*cos(j*pi/12),r*sin(j*pi/12)


def rim_point(i,j):
    a,b = i*pi/50,j*pi/6
    radius = .168+.015*cos(b)
    return cos(a)*radius,sin(a)*radius,.015*sin(b)


def wheel_hardware():
    spokes, trim, hub = map(Surface, ('spokes', 'trim', 'hub'))

    # Turn a radial profile around the column. One mesh per finish.
    def lathe(mesh, x, y, profile, steps=32):
        def point(i, rz):
            a = 2*pi*i/steps
            r, z = rz
            return x+r*cos(a), y+r*sin(a), z
        for low, high in zip(profile, profile[1:]):
            for i in range(steps):
                mesh.quad(point(i, low), point(i+1, low),
                          point(i+1, high), point(i, high))

    lathe(hub, 0, 0, [(.032,-.17),(.032,-.034),(.022,-.031),(0,-.031)])
    lathe(spokes, 0, 0, [(.052,-.034),(.052,-.029),(.025,-.029)])
    lathe(trim, 0, 0, [(.026,-.030),(.026,-.027),(.023,-.027),(.023,-.031)])
    for i in range(6):
        a = pi/6+i*pi/3
        x, y = .036*cos(a), .036*sin(a)
        lathe(trim, x, y, [(.0044,-.029),(.0044,-.025),(.0024,-.025)], 12)
        lathe(hub, x, y, [(.0024,-.025),(0,-.025)], 6)

    for angle in (0, pi, 1.5*pi):
        def edge(r, offset, z):
            return (r*cos(angle)-offset*sin(angle),
                    r*sin(angle)+offset*cos(angle), z)
        # Sweep a tapered plate from the centre out to the grip.
        stations = [(.036,.034,-.029),(.080,.018,-.019),(.16,.012,-.006)]
        for left, right in zip(stations, stations[1:]):
            r, w, z = left
            t, v, h = right
            spokes.quad(edge(r,-w,z), edge(t,-v,h), edge(t,v,h), edge(r,w,z))
    for side in (-1,1):
        x = side*.062
        hub.quad((x-.021,-.042,-.020),(x+.021,-.042,-.020),
                 (x+.021,.046,-.020),(x-.021,.046,-.020))
        for y in (.034,-.030):
            lathe(hub, x, y, [(.010,-.021),(.010,-.009),(0,-.009)], 16)
    for mesh in spokes, trim, hub:
        mesh.write()


def wheels():
    tyre = Surface('tyre')
    alloy = Surface('alloy')
    brake = Surface('brake')
    for side in (-1,1):
        def polar(step, radius, depth):
            return tyre_point(side*depth,step/2,radius)

        def turn(mesh, profile):
            for (r,z),(rr,zz) in zip(profile,profile[1:]):
                for i in range(48):
                    j = i+side
                    mesh.quad(polar(i,r,z),polar(j,r,z),polar(j,rr,zz),polar(i,rr,zz))

        # The tyre ends at the bead so the rotor shows between the spokes.
        turn(tyre, [(.32,0),(.32,.101),(.316,.116),(.307,.126),(.287,.135),
                    (.27,.137),(.265,.139),(.26,.137),(.224,.134),(.208,.126),
                    (.19,.115),(.19,0)])
        turn(alloy, [(.214,.125),(.211,.136),(.202,.14),(.193,.138),(.19,.128),
                     (.19,.103),(.183,.097)])
        turn(brake, [(.16,.038),(.16,.059),(.155,.063),(.088,.063),(.08,.072),
                     (.053,.072),(.048,.118),(0,.118)])
        turn(alloy, [(.061,.087),(.061,.113),(.055,.119),(.03,.119),
                     (.026,.113),(.026,.123),(.021,.127),(0,.127)])
        for i in range(10):
            a = i*4.8
            # Shoulder, recessed spoke face and raised rim end.
            for (r,w,d),(rr,ww,dd) in zip(
                    [(.048,1.16,.11),(.085,.67,.106),(.178,.46,.133)],
                    [(.085,.67,.106),(.178,.46,.133),(.198,.61,.126)]):
                alloy.quad(polar(a-ww,rr,dd),polar(a+ww,rr,dd),
                           polar(a+w,r,d),polar(a-w,r,d),reverse=side<0)
                for edge in (-1,1):
                    alloy.quad(polar(a+edge*w,r,d),polar(a+edge*ww,rr,dd),
                               polar(a+edge*ww,rr,dd-.019),polar(a+edge*w,r,d-.019),
                               reverse=edge*side<0)
        for i in range(5):
            _,y,z = polar(i*9.6,.043,0)
            def lug(k, depth):
                k %= 6
                return side*depth,y+.008*cos(k*pi/3),z+.008*sin(k*pi/3)
            for k in range(6):
                brake.quad(lug(k,.118),lug(k+1,.118),lug(k+1,.13),lug(k,.13),reverse=side<0)
                brake.quad(lug(k,.13),lug(k+1,.13),lug(0,.13),lug(0,.13),reverse=side<0)
    for part in (tyre, alloy, brake):
        part.write()
    suede, stripe = Surface('rim'), Surface('stripe')
    for i in range(100):
        rim = stripe if i in (24,25) else suede
        for j in range(12):
            rim.quad(rim_point(i,j),rim_point(i+1,j),rim_point(i+1,j+1),rim_point(i,j+1))
    suede.write()
    stripe.write()
    wheel_hardware()


def rear_parts():
    # Sweep rounded rectangles along Z. Keep the brake lens separate so
    # the scene can vary its emission without lighting up the surround.
    def rounded(name, width, height, depth, radius):
        mesh = Surface(name)
        def ring(z, inset):
            points = []
            for j in range(4):
                x = (width/2-radius)*(1 if j in (0,3) else -1)
                y = (height/2-radius)*(1 if j < 2 else -1)
                for k in range(5):
                    a = (j+k/4)*pi/2
                    points.append((x+(radius-inset)*cos(a),y+(radius-inset)*sin(a),z))
            return points
        rings = [ring(-depth/2,0), ring(depth*.25,0), ring(depth/2,radius*.32)]
        for i in range(20):
            for a,b in zip(rings,rings[1:]):
                mesh.quad(a[i-1],a[i],b[i],b[i-1])
            mesh.quad((0,0,depth/2),rings[-1][i-1],rings[-1][i],(0,0,depth/2))
        mesh.write()

    rounded('taillight',.21,.125,.05,.026)
    rounded('gasket',.235,.15,.03,.038)
    rounded('bumper',1.36,.16,.12,.042)
    tow, tip = Surface('tow'), Surface('exhaust')
    for i in range(32):
        def point(step,r,z):
            a = step*pi/16
            return r*cos(a),r*sin(a),z
        for radius,depth,next_r,next_z in [(.046,-.18,.046,0),(.046,0,.036,0),(.036,0,.036,-.16)]:
            tip.quad(point(i,radius,depth),point(i+1,radius,depth),
                     point(i+1,next_r,next_z),point(i,next_r,next_z))
        def loop(step,j):
            return point(step,.04+.011*cos(j*pi/4),.011*sin(j*pi/4))
        for j in range(8):
            tow.quad(loop(i,j),loop(i+1,j),loop(i+1,j+1),loop(i,j+1))
    tow.write()
    tip.write()


def spring():
    # One unit high, centred on Y. Only the pitch stretches with travel.
    coil = Surface('spring')
    def point(i,j):
        a, b = i*pi/10, j*pi/4
        r = .066+.010*cos(b)
        return r*cos(a), i/140-.5+.024*sin(b), r*sin(a)
    for i in range(140):
        for j in range(8):
            coil.quad(point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1),reverse=True)
    coil.write()


if __name__ == '__main__':
    rear_parts()
    spring()
    shell()
    wheels()
