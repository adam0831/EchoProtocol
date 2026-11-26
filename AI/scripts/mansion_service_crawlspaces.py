"""Measured, short maintenance passages for the fictional Unreal mansion."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Crawlspace:
    room: str
    wall: str
    wall_mesh: str
    floor: int
    axis: int
    center: int
    face: tuple
    approaches: tuple

    def position(self, across, depth, height):
        return (across,depth,height) if self.axis==1 else (depth,across,height)

    @property
    def cut(self):
        return (*self.position(self.center-63,self.face[0]-1,self.floor-4),
                *self.position(self.center+63,self.face[1]+1,self.floor+127))

    def lining(self,step):
        lo,hi=self.face[0]-6,self.face[1]+6
        x=self.center
        z=self.floor
        boxes=(
            (x-64,lo,z-3,x-60,hi,z+130),
            (x+60,lo,z-3,x+64,hi,z+130),
            (x-60,lo,z+123,x+60,hi,z+130),
            (x-60,lo,z-2,x+60,hi,z+.3),
            (x-65,lo,z-3,x-60,lo+3,z+130),
            (x+60,lo,z-3,x+65,lo+3,z+130),
            (x-65,hi-3,z-3,x-60,hi,z+130),
            (x+60,hi-3,z-3,x+65,hi,z+130),
        )
        return dict(name='SM_Mansion_ServiceSleeve_'+step[5:].upper(),finish='Metal',
                    origin=self.position(x,self.face[0],z),
                    pieces=[(*self.position(*box[:3]),*self.position(*box[3:])) for box in boxes])


CRAWLSPACES={
    'vent_b1':Crawlspace('B_BACK','north','SM_Mansion_BackServiceHallNorth',-360,1,2520,(2340,2360),(2235,2422)),
    'vent_g':Crawlspace('LOCKERS','west','SM_Mansion_StaffLockersWest',0,0,2190,(2990,3010),(2880,3090)),
    'vent_f1':Crawlspace('LAUNDRY','north','SM_Mansion_UpperLaundryNorth',380,1,2670,(2390,2410),(2280,2500)),
    'vent_r':Crawlspace('PLANT_R','west','SM_Mansion_RoofPlantWest',740,0,1540,(3100,3120),(3021,3223)),
}
TRIMS={'vent_g':('SCULL','LOCKERS'),'vent_f1':('LAUNDRY','CLEAN')}


def wall_with_opening(part,space):
    old=tuple(part.get('cuts',()))
    if space.cut in old:return part
    return {**part,'cuts':(*old,space.cut)}
