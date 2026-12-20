import Link from "next/link";
import { Callout } from "@atlas/ui";
import { BreakdownCard, MSN_NAMES, SeriesCard, TECH_NAMES } from "./EnergyCharts";

const STORAGE = ["tech:battery-storage", "tech:pumped-storage", "tech:other-storage"];
const RENEWABLE_TECH = ["tech:wind", "tech:solar", "tech:hydro", "tech:biomass", "tech:geothermal"];

/** Statistics panels for each energy subsector, drawn from the loaded EIA and NRC datasets. */
export function SubsectorData({ slug }: { slug: string }) {
  const grid = (children: React.ReactNode) => <section aria-label="Subsector statistics" className="grid gap-5 xl:grid-cols-2">{children}</section>;
  switch (slug) {
    case "electricity":
      return grid(<>
        <SeriesCard title="Net generation by source" metric="electricity-net-generation" names={MSN_NAMES} from="1990" entities={["msn:NGETPUS", "msn:CLETPUS", "msn:NUETPUS", "msn:WYETPUS", "msn:HVETPUS", "msn:SOETPUS"]} />
        <SeriesCard title="Retail electricity sales by sector" metric="electricity-retail-sales" names={MSN_NAMES} from="1990" entities={["msn:ESRCPUS", "msn:ESCCPUS", "msn:ESICPUS"]} />
        <BreakdownCard title="Operating capacity by technology" metric="operating-generating-capacity" dataset="eia-860m-capacity" exclude={["tech:all"]} names={TECH_NAMES} action={{ href: "/atlas?metric=operating-generating-capacity", label: "By state" }} />
        <BreakdownCard title="Planned capacity by technology" metric="planned-generating-capacity" dataset="eia-860m-capacity" exclude={["tech:all"]} names={TECH_NAMES}
          sub="Developer-reported plans in the EIA-860M inventory. Many planned projects are delayed or cancelled; this is not a forecast." />
        <SeriesCard title="Average retail price by sector" metric="electricity-retail-price" names={MSN_NAMES} from="1990" zeroBased={false} entities={["msn:ESRCUUS", "msn:ESCMUUS", "msn:ESICUUS", "msn:ESTCUUS"]} sub="Nominal cents per kilowatthour, annual average" />
        <SeriesCard title="Monthly net generation by source" metric="electricity-net-generation" names={MSN_NAMES} periodType="month" entities={["msn:NGETPUS", "msn:CLETPUS", "msn:NUETPUS", "msn:WYETPUS", "msn:SOETPUS"]} sub="Seasonal pattern in recent years, million kilowatthours" />
      </>);
    case "petroleum":
      return grid(<>
        <SeriesCard title="Crude oil production" metric="petroleum-supply" names={MSN_NAMES} entities={["msn:PAPRPUS", "msn:NLPRPUS"]} />
        <SeriesCard title="Petroleum imports, exports and products supplied" metric="petroleum-supply" names={MSN_NAMES} entities={["msn:PATCPUS", "msn:PAIMPUS", "msn:PAEXPUS"]} />
        <SeriesCard title="Crude oil prices" metric="crude-oil-price" names={MSN_NAMES} from="1974" zeroBased={false} entities={["msn:RACPUUS", "msn:CODPUUS"]} sub="Nominal dollars per barrel, annual average" />
        <SeriesCard title="Retail gasoline and diesel prices" metric="retail-fuel-price" names={MSN_NAMES} zeroBased={false} entities={["msn:RUUCUUS", "msn:DFONUUS"]} sub="Nominal dollars per gallon including taxes, annual average" />
      </>);
    case "natural-gas":
      return grid(<>
        <SeriesCard title="Natural gas production and consumption" metric="natural-gas-supply" names={MSN_NAMES} entities={["msn:NGMPPUS", "msn:NGPRPUS", "msn:NGTCPUS"]} />
        <SeriesCard title="Natural gas imports and exports" metric="natural-gas-supply" names={MSN_NAMES} entities={["msn:NGIMPUS", "msn:NGEXPUS"]} />
        <SeriesCard title="Natural gas prices" metric="natural-gas-price" names={MSN_NAMES} from="1990" zeroBased={false} entities={["msn:NGCGUUS", "msn:NGRCUUS", "msn:NGINUUS", "msn:NGEIUUS"]} sub="Nominal dollars per thousand cubic feet, annual average" />
        <SeriesCard title="Electricity generated from natural gas" metric="electricity-net-generation" names={MSN_NAMES} from="1990" entities={["msn:NGETPUS"]} />
      </>);
    case "renewable-energy":
      return grid(<>
        <SeriesCard title="Renewable energy by source" metric="renewable-energy" names={MSN_NAMES} entities={["msn:HVTCBUS", "msn:WYTCBUS", "msn:SOTCBUS", "msn:BMTCBUS", "msn:GETCBUS"]} />
        <SeriesCard title="Wind, solar and hydro generation" metric="electricity-net-generation" names={MSN_NAMES} from="1990" entities={["msn:WYETPUS", "msn:SOETPUS", "msn:HVETPUS"]} />
        <BreakdownCard title="Operating renewable capacity" metric="operating-generating-capacity" dataset="eia-860m-capacity" include={RENEWABLE_TECH} names={TECH_NAMES} action={{ href: "/atlas?metric=operating-generating-capacity&entity=tech:solar", label: "Solar by state" }} />
        <BreakdownCard title="Planned renewable capacity" metric="planned-generating-capacity" dataset="eia-860m-capacity" include={RENEWABLE_TECH} names={TECH_NAMES}
          sub="Developer-reported plans; not a forecast." />
      </>);
    case "nuclear-power":
      return grid(<>
        <SeriesCard title="Nuclear share of electricity generation" metric="nuclear-share-of-generation" names={{ "msn:NUETSUS": "Nuclear share" }} entities={["msn:NUETSUS"]} />
        <SeriesCard title="Nuclear capacity factor" metric="nuclear-capacity-factor" names={{ "msn:NUCASUS": "Capacity factor" }} entities={["msn:NUCASUS"]} />
        <SeriesCard title="Operable nuclear units" metric="nuclear-operable-units" names={{ "msn:NUOUPUS": "Operable units" }} entities={["msn:NUOUPUS"]} />
        <SeriesCard title="Reactor power levels reported to the NRC" metric="reactor-mean-power-level" dataset="nrc-reactor-status" periodType="day" zeroBased names={{ "nrc:mean-power": "Mean power level" }} entities={["nrc:mean-power"]}
          sub="Daily mean of the percent-of-full-power levels reported for all U.S. power reactors (national aggregate; refueling outages lower it)" />
      </>);
    case "energy-storage":
      return grid(<>
        <BreakdownCard title="Operating storage capacity" metric="operating-generating-capacity" dataset="eia-860m-capacity" include={STORAGE} names={TECH_NAMES} action={{ href: "/atlas?metric=operating-generating-capacity&entity=tech:battery-storage", label: "Batteries by state" }} />
        <BreakdownCard title="Planned storage capacity" metric="planned-generating-capacity" dataset="eia-860m-capacity" include={STORAGE} names={TECH_NAMES} sub="Developer-reported plans; not a forecast." />
        <BreakdownCard title="Battery energy capacity" metric="battery-energy-capacity" dataset="eia-860m-capacity" include={["tech:battery-storage"]} names={TECH_NAMES}
          sub="Megawatthours reported for operating batteries. Not every battery reports energy capacity, so the total may be understated." />
      </>);
    case "coal":
      return grid(<>
        <SeriesCard title="Coal production and consumption" metric="coal-supply" names={MSN_NAMES} entities={["msn:CLPRPUS", "msn:CLTCPUS"]} />
        <SeriesCard title="Coal imports and exports" metric="coal-supply" names={MSN_NAMES} entities={["msn:CLEXPUS", "msn:CLIMPUS"]} />
        <SeriesCard title="Electricity generated from coal" metric="electricity-net-generation" names={MSN_NAMES} from="1990" entities={["msn:CLETPUS"]} />
      </>);
    case "hydrogen-and-emerging-fuels":
      return <Callout tone="caution" title="No national hydrogen statistics are loaded">The Atlas has no verified, keyless national series for hydrogen production or use, so none is shown. See the DOE Hydrogen Program and the <Link className="link" href="/emerging-tech">Emerging Technologies</Link> module for context.</Callout>;
    default:
      return null;
  }
}
