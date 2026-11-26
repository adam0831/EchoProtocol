"""Drive the real pawn across the measured outdoor path and back."""
import math

import unreal

V = unreal.Vector


class ServiceWalk:
    def __init__(self, player, route, started):
        self.player = player
        self.points = route['waypoints_cm']
        self.queue = list(self.points[1:]) + list(reversed(self.points[:-1]))
        self.outbound_count = len(self.points)-1
        self.started = started
        self.next = 0
        self.last_progress = started
        self.best = float('inf')
        self.fall_start = None
        self.total = 0
        self.previous = None

    def tick(self, uptime):
        if uptime-self.started < .3:
            return None
        assert uptime-self.started < 40, 'The outdoor path did not finish within 40 seconds'
        point = self.player.get_actor_location()
        movement = self.player.get_component_by_class(unreal.CharacterMovementComponent)
        if self.previous:
            self.total += math.hypot(point.x-self.previous.x,point.y-self.previous.y)
        self.previous = point
        if movement.is_moving_on_ground():
            self.fall_start = None
        elif self.fall_start is None:
            self.fall_start = point.z
        else:
            assert self.fall_start-point.z <= 50, f'FELL on outdoor route near {point}'

        for remaining in range(self.next,len(self.queue)):
            x,y,z = self.queue[remaining]
            dx,dy = x-point.x,y-point.y
            distance = math.hypot(dx,dy)
            if distance > 46:
                break
            if remaining == self.outbound_count-1:
                assert abs(point.z-90-z) <= 45, f'Reached wrong elevation near {point}'
            self.next += 1
            self.best = float('inf')
            self.last_progress = uptime
        if self.next == len(self.queue):
            assert movement.is_moving_on_ground()
            assert self.total > 2900, f'Walk shortcut only travelled {self.total:.1f} cm'
            return dict(outbound=True,returned=True,travelled_cm=round(self.total,2),
                        time_seconds=round(uptime-self.started-.3,2),waypoints=len(self.points))
        if distance < self.best-4:
            self.best = distance
            self.last_progress = uptime
        assert uptime-self.last_progress <= 3, f'STUCK on outdoor route at {point}, target {self.queue[self.next]}'
        self.player.add_movement_input(V(dx/distance,dy/distance,0),.65,True)
        return None
