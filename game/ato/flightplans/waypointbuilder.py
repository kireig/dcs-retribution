from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import (
    Iterable,
    Iterator,
    List,
    Optional,
    TYPE_CHECKING,
    Tuple,
    Union,
    Literal,
)

from dcs.mapping import Point, Vector2

from game.ato.flightwaypoint import AltitudeReference, FlightWaypoint
from game.ato.flightwaypointtype import FlightWaypointType
from game.data.weapons import WeaponType
from game.theater import (
    ControlPoint,
    MissionTarget,
    OffMapSpawn,
    TheaterGroundObject,
    TheaterUnit,
)
from game.theater.theatergroup import TheaterGroup
from game.utils import Distance, meters, nautical_miles, feet

AGL_TRANSITION_ALT = 5000

if TYPE_CHECKING:
    from game.transfers import MultiGroupTransport
    from game.ato.flight import Flight


@dataclass(frozen=True)
class StrikeTarget:
    name: str
    target: Union[TheaterGroundObject, TheaterGroup, TheaterUnit, MultiGroupTransport]


class WaypointBuilder:
    def __init__(
        self,
        flight: Flight,
        targets: Optional[List[StrikeTarget]] = None,
    ) -> None:
        coalition = flight.coalition
        self.flight = flight
        self.doctrine = coalition.doctrine
        self.threat_zones = coalition.opponent.threat_zone
        self.navmesh = coalition.nav_mesh
        self.targets = targets
        self._bullseye = coalition.bullseye
        self.settings = self.flight.coalition.game.settings

    @property
    def is_helo(self) -> bool:
        return self.flight.is_helo

    @property
    def get_patrol_altitude(self) -> Distance:
        return self.get_altitude(self.flight.unit_type.preferred_patrol_altitude)

    @property
    def get_cruise_altitude(self) -> Distance:
        return self.get_altitude(self.flight.unit_type.preferred_cruise_altitude)

    @property
    def get_combat_altitude(self) -> Distance:
        return self.get_altitude(self.flight.unit_type.preferred_combat_altitude)

    def get_altitude(self, alt: Distance) -> Distance:
        randomized_alt = feet(round(alt.feet + self.flight.plane_altitude_offset))
        altitude = max(
            self.doctrine.min_combat_altitude,
            min(self.doctrine.max_combat_altitude, randomized_alt),
        )
        return (
            feet(self.settings.heli_combat_alt_agl) if self.flight.is_helo else altitude
        )

    def takeoff(self, departure: ControlPoint) -> FlightWaypoint:
        """Create takeoff waypoint for the given arrival airfield or carrier.

        Note that the takeoff waypoint will automatically be created by pydcs
        when we create the group, but creating our own before generation makes
        the planning code simpler.

        Args:
            departure: Departure airfield or carrier.
        """
        position = departure.position
        if isinstance(departure, OffMapSpawn):
            return FlightWaypoint(
                "NAV",
                FlightWaypointType.NAV,
                position,
                self.get_cruise_altitude,
                description="进入战区（Enter theater）",
                pretty_name="进入战区（Enter theater）",
            )

        return FlightWaypoint(
            "TAKEOFF",
            FlightWaypointType.TAKEOFF,
            position,
            meters(0),
            alt_type="RADIO",
            description="起飞（Takeoff）",
            pretty_name="起飞（Takeoff）",
        )

    def land(self, arrival: ControlPoint) -> FlightWaypoint:
        """Create descent waypoint for the given arrival airfield or carrier.

        Args:
            arrival: Arrival airfield or carrier.
        """
        position = arrival.position
        if isinstance(arrival, OffMapSpawn):
            return FlightWaypoint(
                "NAV",
                FlightWaypointType.NAV,
                position,
                self.get_cruise_altitude,
                description="离开战区（Exit theater）",
                pretty_name="离开战区（Exit theater）",
            )

        return FlightWaypoint(
            "LANDING",
            FlightWaypointType.LANDING_POINT,
            position,
            meters(0),
            alt_type="RADIO",
            description="着陆（Land）",
            pretty_name="着陆（Land）",
            control_point=arrival,
        )

    def divert(self, divert: Optional[ControlPoint]) -> Optional[FlightWaypoint]:
        """Create divert waypoint for the given arrival airfield or carrier.

        Args:
            divert: Divert airfield or carrier.
        """
        if divert is None:
            return None

        position = divert.position
        altitude_type: AltitudeReference = "BARO"
        if isinstance(divert, OffMapSpawn):
            altitude = self.get_cruise_altitude
            altitude_type = "RADIO" if self.is_helo else altitude_type
        else:
            altitude = meters(0)
            altitude_type = "RADIO"

        return FlightWaypoint(
            "DIVERT",
            FlightWaypointType.DIVERT,
            position,
            altitude,
            alt_type=altitude_type,
            description="备降（Divert）",
            pretty_name="备降（Divert）",
            only_for_player=True,
            control_point=divert,
        )

    def bullseye(self) -> FlightWaypoint:
        return FlightWaypoint(
            "BULLSEYE",
            FlightWaypointType.BULLSEYE,
            self._bullseye.position,
            meters(0),
            description="航线基准点（Bullseye）",
            pretty_name="航线基准点（Bullseye）",
            only_for_player=True,
        )

    def hold(self, position: Point) -> FlightWaypoint:
        alt_type: AltitudeReference = "BARO"
        if self.is_helo or self.get_combat_altitude.feet <= AGL_TRANSITION_ALT:
            alt_type = "RADIO"

        return FlightWaypoint(
            "HOLD",
            FlightWaypointType.LOITER,
            position,
            # TODO: dedicated altitude setting for holding
            self.get_cruise_altitude if self.is_helo else self.get_combat_altitude,
            alt_type,
            description="等待推送时间（Wait until push time）",
            pretty_name="等待（Hold）",
        )

    def join(self, position: Point) -> FlightWaypoint:
        alt_type: AltitudeReference = "BARO"
        if self.is_helo or self.get_cruise_altitude.feet <= AGL_TRANSITION_ALT:
            alt_type = "RADIO"

        return FlightWaypoint(
            "JOIN",
            FlightWaypointType.JOIN,
            position,
            self.get_cruise_altitude,
            alt_type,
            description="与编队会合（Rendezvous with package）",
            pretty_name="会合（Join）",
        )

    def refuel(self, position: Point) -> FlightWaypoint:
        alt_type: AltitudeReference = "BARO"
        if self.is_helo or self.get_cruise_altitude.feet <= AGL_TRANSITION_ALT:
            alt_type = "RADIO"

        return FlightWaypoint(
            "REFUEL",
            FlightWaypointType.REFUEL,
            position,
            self.get_cruise_altitude,
            alt_type,
            description="从加油机受油（Refuel from tanker）",
            pretty_name="受油（Refuel）",
        )

    def split(self, position: Point) -> FlightWaypoint:
        alt_type: AltitudeReference = "BARO"
        if self.is_helo or self.get_combat_altitude.feet <= AGL_TRANSITION_ALT:
            alt_type = "RADIO"

        return FlightWaypoint(
            "SPLIT",
            FlightWaypointType.SPLIT,
            position,
            self.get_combat_altitude,
            alt_type,
            description="脱离编队（Depart from package）",
            pretty_name="脱离（Split）",
        )

    def ingress(
        self,
        ingress_type: FlightWaypointType,
        position: Point,
        objective: MissionTarget,
    ) -> FlightWaypoint:
        alt = self.get_combat_altitude
        if ingress_type in [
            FlightWaypointType.INGRESS_CAS,
            FlightWaypointType.INGRESS_OCA_AIRCRAFT,
            FlightWaypointType.INGRESS_ARMED_RECON,
        ]:
            alt = self._adjust_altitude_for_clouds(alt)

        alt_type: AltitudeReference = "BARO"
        if self.is_helo or self.flight.is_hercules:
            alt_type = "RADIO"
            alt = (
                feet(self.flight.coalition.game.settings.heli_combat_alt_agl)
                if self.is_helo
                else feet(1000)
            )
        elif alt.feet <= AGL_TRANSITION_ALT:
            alt_type = "RADIO"

        heading = objective.position.heading_between_point(position)

        return FlightWaypoint(
            "INGRESS",
            ingress_type,
            (
                objective.position.point_from_heading(heading, nautical_miles(5).meters)
                if self.is_helo
            else position
            ),
            alt,
            alt_type,
            description=self._target_label("进入目标区", "INGRESS on", objective.name),
            pretty_name=self._target_label("进入目标区", "INGRESS on", objective.name),
            targets=objective.strike_targets,
        )

    def _adjust_altitude_for_clouds(self, alt: Distance) -> Distance:
        weather = self.flight.coalition.game.conditions.weather
        max_alt = feet(math.inf)
        if weather.clouds and (
            weather.clouds.preset
            and "overcast" in weather.clouds.preset.description.lower()
            or weather.clouds.density > 5
        ):
            max_alt = meters(
                max(feet(500).meters, weather.clouds.base - feet(500).meters)
            )
        return min(alt, max_alt)

    def egress(self, position: Point, target: MissionTarget) -> FlightWaypoint:
        alt_type: AltitudeReference = "BARO"
        if self.is_helo or self.get_combat_altitude.feet <= AGL_TRANSITION_ALT:
            alt_type = "RADIO"

        return FlightWaypoint(
            "EGRESS",
            FlightWaypointType.EGRESS,
            position,
            self.get_combat_altitude,
            alt_type,
            description=self._target_label("离开目标区", "EGRESS from", target.name),
            pretty_name=self._target_label("离开目标区", "EGRESS from", target.name),
        )

    def bai_group(self, target: StrikeTarget) -> FlightWaypoint:
        return self._target_point(
            target, self._target_label("攻击", "ATTACK", target.name)
        )

    def dead_point(self, target: StrikeTarget) -> FlightWaypoint:
        return self._target_point(
            target, self._target_label("打击", "STRIKE", target.name)
        )

    def sead_point(self, target: StrikeTarget) -> FlightWaypoint:
        return self._target_point(
            target, self._target_label("打击", "STRIKE", target.name)
        )

    def strike_point(self, target: StrikeTarget) -> FlightWaypoint:
        return self._target_point(
            target, self._target_label("打击", "STRIKE", target.name)
        )

    @staticmethod
    def _target_label(chinese_action: str, english_action: str, target_name: str) -> str:
        """Return a player-facing bilingual label for a mission target."""
        return f"{chinese_action}：{target_name}（{english_action} {target_name}）"

    @staticmethod
    def _target_point(target: StrikeTarget, description: str) -> FlightWaypoint:
        return FlightWaypoint(
            target.name,
            FlightWaypointType.TARGET_POINT,
            (
                target.target.ground_object.position
                if isinstance(target.target, TheaterGroup)
                else target.target.position
            ),
            meters(0),
            "RADIO",
            description=description,
            pretty_name=description,
            # The target waypoints are only for the player's benefit. AI tasks for
            # the target are set on the ingress point so that they begin their attack
            # *before* reaching the target.
            only_for_player=True,
        )

    def strike_area(self, target: MissionTarget) -> FlightWaypoint:
        return self._target_area(
            self._target_label("打击目标区", "STRIKE", target.name),
            target,
            internal_name=f"STRIKE {target.name}",
        )

    def sead_area(self, target: MissionTarget) -> FlightWaypoint:
        alt_type: AltitudeReference = "BARO"
        if self.get_combat_altitude.feet <= AGL_TRANSITION_ALT:
            alt_type = "RADIO"

        return self._target_area(
            self._target_label("压制敌防空", "SEAD on", target.name),
            target,
            altitude=self.get_combat_altitude,
            alt_type=alt_type,
            internal_name=f"SEAD on {target.name}",
        )

    def dead_area(self, target: MissionTarget) -> FlightWaypoint:
        return self._target_area(
            self._target_label("摧毁敌防空", "DEAD on", target.name),
            target,
            internal_name=f"DEAD on {target.name}",
        )

    def armed_recon_area(self, target: MissionTarget) -> FlightWaypoint:
        # Force AI aircraft to fly towards target area
        alt = self.get_combat_altitude
        alt = self._adjust_altitude_for_clouds(alt)
        alt_type: AltitudeReference = "BARO"
        if self.is_helo or alt.feet <= AGL_TRANSITION_ALT:
            alt_type = "RADIO"
        return self._target_area(
            self._target_label("武装侦察", "ARMED RECON", target.name),
            target,
            altitude=alt,
            alt_type=alt_type,
            flyover=True,
            internal_name=f"ARMED RECON {target.name}",
        )

    def oca_strike_area(self, target: MissionTarget) -> FlightWaypoint:
        return self._target_area(
            self._target_label("攻击", "ATTACK", target.name),
            target,
            flyover=True,
            internal_name=f"ATTACK {target.name}",
        )

    def assault_area(self, target: MissionTarget) -> FlightWaypoint:
        """A destination waypoint used by air-assault ground troops.

        This waypoint is an implementation detail for CTLD and should not be followed by
        aircraft.
        """
        # TODO: Add a property that can hide this waypoint from the player's flight
        # plan.
        return self._target_area(
            self._target_label("空中突击", "ASSAULT", target.name),
            target,
            internal_name=f"ASSAULT {target.name}",
        )

    def _target_area(
        self,
        name: str,
        location: MissionTarget,
        flyover: bool = False,
        altitude: Distance = meters(0),
        alt_type: AltitudeReference = "RADIO",
        internal_name: str | None = None,
    ) -> FlightWaypoint:
        waypoint = FlightWaypoint(
            internal_name or name,
            FlightWaypointType.TARGET_GROUP_LOC,
            location.position,
            altitude,
            alt_type,
            description=name,
            pretty_name=name,
        )

        # Most target waypoints are only for the player's benefit. AI tasks for
        # the target are set on the ingress point so they begin their attack
        # *before* reaching the target.
        #
        # The exception is for flight plans that require passing over the
        # target. For example, OCA strikes need to get close enough to detect
        # the targets in their engagement zone or they will RTB immediately.
        if flyover:
            waypoint.flyover = True
        else:
            waypoint.only_for_player = True
        return waypoint

    def cas(self, position: Point, altitude: Distance) -> FlightWaypoint:
        weather = self.flight.coalition.game.conditions.weather
        if weather.clouds and (
            weather.clouds.preset
            and "overcast" in weather.clouds.preset.description.lower()
            or weather.clouds.density > 5
        ):
            altitude = meters(
                max(feet(500).meters, weather.clouds.base - feet(500).meters)
            )
        return FlightWaypoint(
            "CAS",
            FlightWaypointType.CAS,
            position,
            (
                feet(self.flight.coalition.game.settings.heli_combat_alt_agl)
                if self.is_helo
                else max(meters(1000), altitude)
            ),
            "RADIO",
            description="执行近距空中支援（Provide CAS）",
            pretty_name="近距空中支援（CAS）",
        )

    @staticmethod
    def race_track_start(position: Point, altitude: Distance) -> FlightWaypoint:
        """Creates a racetrack start waypoint.

        Args:
            position: Position of the waypoint.
            altitude: Altitude of the racetrack.
        """
        baro: AltitudeReference = "BARO"
        return FlightWaypoint(
            "RACETRACK START",
            FlightWaypointType.PATROL_TRACK,
            position,
            altitude,
            "RADIO" if altitude.feet <= AGL_TRANSITION_ALT else baro,
            description="在本点与下一点之间进行盘旋（Orbit between this point and the next point）",
            pretty_name="盘旋航线起点（Race-track start）",
        )

    @staticmethod
    def race_track_end(position: Point, altitude: Distance) -> FlightWaypoint:
        """Creates a racetrack end waypoint.

        Args:
            position: Position of the waypoint.
            altitude: Altitude of the racetrack.
        """
        baro: AltitudeReference = "BARO"
        return FlightWaypoint(
            "RACETRACK END",
            FlightWaypointType.PATROL,
            position,
            altitude,
            "RADIO" if altitude.feet <= AGL_TRANSITION_ALT else baro,
            description="在本点与上一点之间进行盘旋（Orbit between this point and the previous point）",
            pretty_name="盘旋航线终点（Race-track end）",
        )

    def race_track(
        self, start: Point, end: Point, altitude: Distance
    ) -> Tuple[FlightWaypoint, FlightWaypoint]:
        """Creates two waypoint for a racetrack orbit.

        Args:
            start: The beginning racetrack waypoint.
            end: The ending racetrack waypoint.
            altitude: The racetrack altitude.
        """
        return (
            self.race_track_start(start, altitude),
            self.race_track_end(end, altitude),
        )

    @staticmethod
    def orbit(start: Point, altitude: Distance) -> FlightWaypoint:
        """Creates an circular orbit point.

        Args:
            start: Position of the waypoint.
            altitude: Altitude of the racetrack.
        """
        baro: AltitudeReference = "BARO"
        return FlightWaypoint(
            "ORBIT",
            FlightWaypointType.LOITER,
            start,
            altitude,
            "RADIO" if altitude.feet <= AGL_TRANSITION_ALT else baro,
            description="以本点为锚点保持盘旋（Anchor and hold at this point）",
            pretty_name="盘旋（Orbit）",
        )

    def sead_search(self, target: MissionTarget) -> FlightWaypoint:
        hold = self._sead_search_point(target)
        baro: AltitudeReference = "BARO"
        return FlightWaypoint(
            "SEAD Search",
            FlightWaypointType.NAV,
            hold,
            self.get_combat_altitude,
            "RADIO" if self.get_combat_altitude.feet <= AGL_TRANSITION_ALT else baro,
            description="以本点为锚点搜索敌防空目标（Anchor and search from this point）",
            pretty_name="敌防空搜索（SEAD Search）",
        )

    def sead_sweep(self, target: MissionTarget) -> FlightWaypoint:
        hold = self._sead_search_point(target)
        baro: AltitudeReference = "BARO"
        return FlightWaypoint(
            "SEAD Sweep",
            FlightWaypointType.NAV,
            hold,
            self.get_combat_altitude,
            "RADIO" if self.get_combat_altitude.feet <= AGL_TRANSITION_ALT else baro,
            description="以本点为锚点搜索敌防空目标（Anchor and search from this point）",
            pretty_name="敌防空扫荡（SEAD Sweep）",
        )

    def _sead_search_point(self, target: MissionTarget) -> Point:
        """Creates custom waypoint for AI SEAD flights
            to avoid having them fly all the way to the SAM site.
        Args:
            target: Target information.
        """
        # Use the threat range as offset distance to avoid flying all the way to the SAM site
        assert self.flight.package.waypoints
        ingress = self.flight.package.waypoints.ingress
        ingress2tgt_dist = ingress.distance_to_point(target.position)
        threat_range = nautical_miles(
            self.flight.coalition.game.settings.sead_threat_buffer_min_distance
        ).meters
        if target.strike_targets:
            factor = (
                0.8
                if self.flight.any_member_has_weapon_of_type(WeaponType.ARM)
                else 1.1
            )
            threat_range = (
                factor * max([x.threat_range for x in target.strike_targets]).meters
            )
        hdg = target.position.heading_between_point(ingress)
        hold = target.position.point_from_heading(
            hdg, min(threat_range, ingress2tgt_dist * 0.95)
        )
        return hold

    def escort_hold(self, start: Point) -> FlightWaypoint:
        """Creates custom waypoint for escort flights that need to hold.

        Args:
            start: Position of the waypoint.
        """
        altitude = self.get_combat_altitude

        alt_type: Literal["BARO", "RADIO"] = "BARO"
        if self.is_helo or altitude.feet <= AGL_TRANSITION_ALT:
            alt_type = "RADIO"

        return FlightWaypoint(
            "ESCORT HOLD",
            FlightWaypointType.CUSTOM,
            start,
            altitude,
            alt_type=alt_type,
            description="以本点为锚点保持待机（Anchor and hold at this point）",
            pretty_name="护航待机（Escort Hold）",
        )

    @staticmethod
    def sweep_start(position: Point, altitude: Distance) -> FlightWaypoint:
        """Creates a sweep start waypoint.

        Args:
            position: Position of the waypoint.
            altitude: Altitude of the sweep in meters.
        """
        baro: AltitudeReference = "BARO"
        return FlightWaypoint(
            "SWEEP START",
            FlightWaypointType.INGRESS_SWEEP,
            position,
            altitude,
            "RADIO" if altitude.feet <= AGL_TRANSITION_ALT else baro,
            description="前往目标并与敌机交战（Proceed to the target and engage enemy aircraft）",
            pretty_name="扫荡起点（Sweep start）",
        )

    @staticmethod
    def sweep_end(position: Point, altitude: Distance) -> FlightWaypoint:
        """Creates a sweep end waypoint.

        Args:
            position: Position of the waypoint.
            altitude: Altitude of the sweep in meters.
        """
        baro: AltitudeReference = "BARO"
        return FlightWaypoint(
            "SWEEP END",
            FlightWaypointType.EGRESS,
            position,
            altitude,
            "RADIO" if altitude.feet <= AGL_TRANSITION_ALT else baro,
            description="扫荡结束（End of sweep）",
            pretty_name="扫荡终点（Sweep end）",
        )

    def sweep(
        self, start: Point, end: Point, altitude: Distance
    ) -> Tuple[FlightWaypoint, FlightWaypoint]:
        """Creates two waypoint for a racetrack orbit.

        Args:
            start: The beginning of the sweep.
            end: The end of the sweep.
            altitude: The sweep altitude.
        """
        return self.sweep_start(start, altitude), self.sweep_end(end, altitude)

    def escort(
        self,
        ingress: Point,
        target: MissionTarget,
    ) -> Tuple[FlightWaypoint, FlightWaypoint]:
        """Creates the waypoints needed to escort the package.

        Args:
            ingress: The package ingress point.
            target: The mission target.
        """
        alt_type: AltitudeReference = "BARO"
        if self.is_helo or self.get_combat_altitude.feet <= AGL_TRANSITION_ALT:
            alt_type = "RADIO"

        # This would preferably be no points at all, and instead the Escort task
        # would begin on the join point and end on the split point, however the
        # escort task does not appear to work properly (see the longer
        # description in gen.aircraft.JoinPointBuilder), so instead we give
        # the escort flights a flight plan including the ingress point and target area.
        ingress_wp = self.ingress(FlightWaypointType.INGRESS_ESCORT, ingress, target)

        return ingress_wp, FlightWaypoint(
            "TARGET",
            FlightWaypointType.TARGET_GROUP_LOC,
            target.position,
            self.get_combat_altitude,
            alt_type,
            description=f"护航编队（Escort the package）：{target.name}",
            pretty_name=f"护航目标区：{target.name}（Target area）",
        )

    @staticmethod
    def pickup_zone(pick_up: MissionTarget) -> FlightWaypoint:
        """Creates a pickup landing zone waypoint
        This waypoint is used to generate the Trigger Zone used for AirAssault and
        AirLift using the CTLD plugin (see LogisticsGenerator)
        """
        return FlightWaypoint(
            "PICKUPZONE",
            FlightWaypointType.PICKUP_ZONE,
            pick_up.position,
            meters(0),
            "RADIO",
            description=f"从 {pick_up.name} 接收货物（Pick up cargo from {pick_up.name}）",
            pretty_name=f"接货区：{pick_up.name}（Pick-up zone）",
        )

    def dropoff_zone(self, drop_off: MissionTarget) -> FlightWaypoint:
        """Creates a dropoff landing zone waypoint
        This waypoint is used to generate the Trigger Zone used for AirAssault and
        AirLift using the CTLD plugin (see LogisticsGenerator)
        """
        alt = self.get_combat_altitude if self.flight.is_helo else meters(0)

        return FlightWaypoint(
            "DROPOFFZONE",
            FlightWaypointType.DROPOFF_ZONE,
            drop_off.position,
            alt,
            "RADIO",
            description=f"在 {drop_off.name} 投放货物（Drop off cargo at {drop_off.name}）",
            pretty_name=f"投放区：{drop_off.name}（Drop-off zone）",
        )

    @staticmethod
    def cargo_stop(control_point: ControlPoint) -> FlightWaypoint:
        """Creates a cargo stop waypoint.
        This waypoint is used by AirLift as a landing and stopover waypoint
        """
        return FlightWaypoint(
            "CARGOSTOP",
            FlightWaypointType.CARGO_STOP,
            control_point.position,
            meters(0),
            "RADIO",
            description=f"在 {control_point.name} 停留装卸货物（Stop for cargo at {control_point.name}）",
            pretty_name=f"货运停靠点：{control_point.name}（Cargo stop）",
            control_point=control_point,
        )

    @staticmethod
    def nav(
        position: Point, altitude: Distance, altitude_is_agl: bool = False
    ) -> FlightWaypoint:
        """Creates a navigation point.

        Args:
            position: Position of the waypoint.
            altitude: Altitude of the waypoint.
            altitude_is_agl: True for altitude is AGL. False if altitude is MSL.
        """
        alt_type: AltitudeReference = "BARO"
        if altitude_is_agl or altitude.feet <= AGL_TRANSITION_ALT:
            alt_type = "RADIO"

        return FlightWaypoint(
            "NAV",
            FlightWaypointType.NAV,
            position,
            altitude,
            alt_type,
            description="导航点（NAV）",
            pretty_name="导航（Nav）",
        )

    def nav_path(
        self, a: Point, b: Point, altitude: Distance, altitude_is_agl: bool = False
    ) -> List[FlightWaypoint]:
        path = self.clean_nav_points(self.navmesh.shortest_path(a, b))
        return [self.nav(self.perturb(p), altitude, altitude_is_agl) for p in path]

    def clean_nav_points(self, points: Iterable[Point]) -> Iterator[Point]:
        # Examine a sliding window of three waypoints. `current` is the waypoint
        # being checked for prunability. `previous` is the last emitted waypoint
        # before `current`. `nxt` is the waypoint after `current`.
        previous: Optional[Point] = None
        current: Optional[Point] = None
        for nxt in points:
            if current is None:
                current = nxt
                continue
            if previous is None:
                previous = current
                current = nxt
                continue

            if self.nav_point_prunable(previous, current, nxt):
                current = nxt
                continue

            yield current
            previous = current
            current = nxt

    def nav_point_prunable(self, previous: Point, current: Point, nxt: Point) -> bool:
        previous_threatened = self.threat_zones.path_threatened(previous, current)
        next_threatened = self.threat_zones.path_threatened(current, nxt)
        pruned_threatened = self.threat_zones.path_threatened(previous, nxt)
        previous_distance = meters(previous.distance_to_point(current))
        distance = meters(current.distance_to_point(nxt))
        distance_without = previous_distance + distance
        if distance > distance_without:
            # Don't prune paths to make them longer.
            return False

        # We could shorten the path by removing the intermediate
        # waypoint. Do so if the new path isn't higher threat.
        if not pruned_threatened:
            # The new path is not threatened, so safe to prune.
            return True

        # The new path is threatened. Only allow if both paths were
        # threatened anyway.
        return previous_threatened and next_threatened

    @staticmethod
    def perturb(point: Point, deviation: Distance = nautical_miles(1)) -> Point:
        x_adj = random.randint(int(-deviation.meters), int(deviation.meters))
        y_adj = random.randint(int(-deviation.meters), int(deviation.meters))
        return point + Vector2(x_adj, y_adj)

    @staticmethod
    def recovery_tanker(position: Point) -> FlightWaypoint:
        alt_type: AltitudeReference = "BARO"

        return FlightWaypoint(
            "RECOVERY",
            FlightWaypointType.RECOVERY_TANKER,
            position,
            feet(6000),
            alt_type,
            description="供航母回收使用的加油机（Recovery tanker for aircraft carriers）",
            pretty_name="回收加油机（Recovery）",
            only_for_player=True,  # for visual purposes in Retribution only
        )
