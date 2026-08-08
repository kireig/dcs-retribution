import { selectMapCenter } from "../../api/mapSlice";
import { useAppSelector } from "../../app/hooks";
import AircraftLayer from "../aircraftlayer";
import AirDefenseRangeLayer from "../airdefenserangelayer";
import CombatLayer from "../combatlayer";
import ControlPointsLayer from "../controlpointslayer";
import CullingExclusionZones from "../cullingexclusionzones/CullingExclusionZones";
import FlightPlansLayer from "../flightplanslayer";
import FrontLinesLayer from "../frontlineslayer";
import Iadsnetworklayer from "../iadsnetworklayer";
import NavMeshLayer from "../navmesh/NavMeshLayer";
import LeafletRuler from "../ruler/Ruler";
import SupplyRoutesLayer from "../supplyrouteslayer";
import TerrainZonesLayers from "../terrainzones/TerrainZonesLayers";
import TgosLayer from "../tgoslayer/TgosLayer";
import { CoalitionThreatZones } from "../threatzones";
import { WaypointDebugZonesControls } from "../waypointdebugzones/WaypointDebugZonesControls";
import "./LiberationMap.css";
import { Map } from "leaflet";
import { useEffect, useRef } from "react";
import { BasemapLayer } from "react-esri-leaflet";
import { LayersControl, MapContainer, ScaleControl } from "react-leaflet";
import { t } from "../../locales/zh_CN";

export default function LiberationMap() {
  const map = useRef<Map>(null);
  const mapCenter = useAppSelector(selectMapCenter);
  useEffect(() => {
    map.current?.setView(mapCenter, map.current?.getZoom() ?? 8, { animate: true, duration: 1 });
  });
  return (
    <MapContainer zoom={map.current?.getZoom() ?? 8} zoomControl={false} ref={map}>
      <ScaleControl />
      <LeafletRuler />
      <LayersControl collapsed={false}>
        <LayersControl.BaseLayer name={t("Imagery Clarity")} checked>
          <BasemapLayer name="ImageryClarity" />
        </LayersControl.BaseLayer>
        <LayersControl.BaseLayer name={t("Imagery Firefly")}>
          <BasemapLayer name="ImageryFirefly" />
        </LayersControl.BaseLayer>
        <LayersControl.BaseLayer name={t("Topographic")}>
          <BasemapLayer name="Topographic" />
        </LayersControl.BaseLayer>
        <LayersControl.Overlay name={t("Control points")} checked>
          <ControlPointsLayer />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Aircraft")} checked>
          <AircraftLayer />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Active combat")} checked>
          <CombatLayer />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Air defenses")} checked>
          <TgosLayer categories={["aa"]} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("LORAD")}>
          <TgosLayer categories={["aa"]} task={"LORAD"} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("MERAD")}>
          <TgosLayer categories={["aa"]} task={"MERAD"} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("SHORAD")}>
          <TgosLayer categories={["aa"]} task={"SHORAD"} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("AAA")}>
          <TgosLayer categories={["aa"]} task={"AAA"} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Factories")} checked>
          <TgosLayer categories={["factory"]} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Ships")} checked>
          <TgosLayer categories={["ship"]} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Other ground objects")} checked>
          <TgosLayer categories={["aa", "factory", "ship"]} exclude />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Supply routes")} checked>
          <SupplyRoutesLayer />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Front lines")} checked>
          <FrontLinesLayer />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Enemy SAM threat range")} checked>
          <AirDefenseRangeLayer blue={false} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Enemy SAM detection range")}>
          <AirDefenseRangeLayer blue={false} detection />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Enemy IADS Network")}>
          <Iadsnetworklayer blue={false} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Allied SAM threat range")}>
          <AirDefenseRangeLayer blue={true} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Allied SAM detection range")}>
          <AirDefenseRangeLayer blue={true} detection />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Allied IADS Network")}>
          <Iadsnetworklayer blue={true} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Selected flight plan")}>
          <FlightPlansLayer selectedOnly />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("All blue flight plans")} checked>
          <FlightPlansLayer blue={true} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("All red flight plans")}>
          <FlightPlansLayer blue={false} />
        </LayersControl.Overlay>
      </LayersControl>
      <LayersControl position="topleft">
        <CoalitionThreatZones blue={true} />
        <CoalitionThreatZones blue={false} />
        <LayersControl.Overlay name={t("Blue navmesh")}>
          <NavMeshLayer blue={true} />
        </LayersControl.Overlay>
        <LayersControl.Overlay name={t("Red navmesh")}>
          <NavMeshLayer blue={false} />
        </LayersControl.Overlay>
        <TerrainZonesLayers />
        <CullingExclusionZones />
        <WaypointDebugZonesControls />
      </LayersControl>
    </MapContainer>
  );
}
