import { ThreatZoneFilter, ThreatZonesLayer } from "./ThreatZonesLayer";
import { LayersControl } from "react-leaflet";
import { coalitionName } from "../../locales/zh_CN";

interface CoalitionThreatZonesProps {
  blue: boolean;
}

export function CoalitionThreatZones(props: CoalitionThreatZonesProps) {
  const color = coalitionName(props.blue);
  return (
    <>
      <LayersControl.Overlay name={`${color}威胁区：全部`}>
        <ThreatZonesLayer blue={props.blue} filter={ThreatZoneFilter.FULL} />
      </LayersControl.Overlay>
      <LayersControl.Overlay name={`${color}威胁区：飞机`}>
        <ThreatZonesLayer
          blue={props.blue}
          filter={ThreatZoneFilter.AIRCRAFT}
        />
      </LayersControl.Overlay>
      <LayersControl.Overlay name={`${color}威胁区：防空单位`}>
        <ThreatZonesLayer
          blue={props.blue}
          filter={ThreatZoneFilter.AIR_DEFENSES}
        />
      </LayersControl.Overlay>
      <LayersControl.Overlay name={`${color}威胁区：雷达 SAM`}>
        <ThreatZonesLayer
          blue={props.blue}
          filter={ThreatZoneFilter.RADAR_SAMS}
        />
      </LayersControl.Overlay>
    </>
  );
}
