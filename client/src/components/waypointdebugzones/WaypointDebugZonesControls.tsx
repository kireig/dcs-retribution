import { selectSelectedFlightId } from "../../api/flightsSlice";
import { useAppSelector } from "../../app/hooks";
import { HoldZonesLayer } from "./HoldZones";
import { JoinZonesLayer } from "./JoinZones";
import { LayersControl } from "react-leaflet";
import { t } from "../../locales/zh_CN";

const ENABLE_EXPENSIVE_DEBUG_TOOLS = false;

export function WaypointDebugZonesControls() {
  const selectedFlightId = useAppSelector(selectSelectedFlightId);

  if (!ENABLE_EXPENSIVE_DEBUG_TOOLS) {
    return <></>;
  }

  return (
    <>
      <LayersControl.Overlay name={t("Join zones")}>
        <JoinZonesLayer flightId={selectedFlightId} />
      </LayersControl.Overlay>
      <LayersControl.Overlay name={t("Hold zones")}>
        <HoldZonesLayer flightId={selectedFlightId} />
      </LayersControl.Overlay>
    </>
  );
}
