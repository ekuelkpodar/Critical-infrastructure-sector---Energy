// The 38 modules, organised into eight navigation groups. `n` is the module number in the specification.
export type Module = { n: number; href: string; title: string; purpose: string; icon: string };
export type NavGroup = { key: string; title: string; blurb: string; modules: Module[] };

export const NAV: NavGroup[] = [
  { key: "explore", title: "Explore", blurb: "Start here: the energy sector at a glance, as flows, on the map and as a network of ideas.", modules: [
    { n: 1, href: "/overview", title: "National Energy Overview", purpose: "Executive energy sector dashboard", icon: "LayoutDashboard" },
    { n: 2, href: "/energy-flow", title: "Energy Flow Explorer", purpose: "Interactive national energy flow diagram", icon: "Workflow" },
    { n: 3, href: "/atlas", title: "Geographic Atlas", purpose: "State energy statistics on a map", icon: "Map" },
    { n: 4, href: "/graph", title: "Knowledge Graph", purpose: "Interactive semantic relationships", icon: "Share2" },
    { n: 5, href: "/cross-sector", title: "Cross-Sector Dependencies", purpose: "Energy as a lifeline for the other 15 sectors", icon: "Waypoints" },
  ]},
  { key: "systems", title: "Energy Systems", blurb: "How each part of the sector works, with its statistics.", modules: [
    { n: 6, href: "/segments/electricity", title: "Electricity and the Grid", purpose: "Generation, transmission and distribution", icon: "Zap" },
    { n: 7, href: "/segments/petroleum", title: "Petroleum", purpose: "Crude oil, refining and fuels", icon: "Fuel" },
    { n: 8, href: "/segments/natural-gas", title: "Natural Gas", purpose: "Production, pipelines, storage and LNG", icon: "Flame" },
    { n: 9, href: "/segments/renewable-energy", title: "Renewable Energy", purpose: "Wind, solar, hydro, geothermal and biomass", icon: "Sun" },
    { n: 10, href: "/segments/nuclear-power", title: "Nuclear Electricity", purpose: "Reactors, capacity and safety", icon: "Atom" },
    { n: 11, href: "/segments/energy-storage", title: "Energy Storage", purpose: "Batteries, pumped hydro and new storage", icon: "BatteryCharging" },
    { n: 12, href: "/segments/coal", title: "Coal", purpose: "Coal supply and its role in power", icon: "Mountain" },
    { n: 13, href: "/segments/hydrogen-and-emerging-fuels", title: "Hydrogen and Emerging Fuels", purpose: "Hydrogen, low-carbon fuels and new carriers", icon: "Sparkles" },
  ]},
  { key: "industry", title: "Industry", blurb: "Who takes part, what they operate and how the industry is classified.", modules: [
    { n: 14, href: "/industries", title: "Energy Industries", purpose: "NAICS energy industries and their statistics", icon: "Factory" },
    { n: 15, href: "/ecosystem", title: "Industry Ecosystem", purpose: "Interactive energy industry structure", icon: "Network" },
    { n: 16, href: "/facilities", title: "Energy Facility Types", purpose: "Educational profiles of facility types", icon: "Building2" },
    { n: 17, href: "/organizations", title: "Energy Institutions", purpose: "Agencies, grid operators, labs and associations", icon: "Landmark" },
  ]},
  { key: "intelligence", title: "Intelligence", blurb: "Statistics, value chains, prices and emissions - each number with its source.", modules: [
    { n: 18, href: "/supply-chain", title: "Energy Value Chain", purpose: "From resource to end use", icon: "GitBranch" },
    { n: 19, href: "/resources", title: "Energy Resources", purpose: "Fuels, renewable resources and minerals", icon: "Pickaxe" },
    { n: 20, href: "/statistics", title: "National Energy Statistics", purpose: "Production, consumption, generation and capacity", icon: "BarChart3" },
    { n: 21, href: "/trade", title: "Energy Trade", purpose: "Imports and exports of energy", icon: "Ship" },
    { n: 22, href: "/economy", title: "Energy Economics", purpose: "Prices, expenditures, employment and industry", icon: "TrendingUp" },
    { n: 23, href: "/environment", title: "Emissions and Environment", purpose: "Energy-related CO2 and renewables", icon: "Leaf" },
  ]},
  { key: "security", title: "Security and Reliability", blurb: "How the sector defends its systems and keeps the lights on.", modules: [
    { n: 24, href: "/technology", title: "Grid and OT Technology", purpose: "Control systems, protection and generation technology", icon: "Cpu" },
    { n: 25, href: "/cyber", title: "Cybersecurity Intelligence", purpose: "Energy threat landscape, defensively explained", icon: "ShieldAlert" },
    { n: 26, href: "/cyber-defense", title: "Cyber Defense Center", purpose: "Defensive controls mapped to NERC CIP, C2M2 and NIST", icon: "ShieldCheck" },
    { n: 27, href: "/physical-security", title: "Physical Security", purpose: "Protecting substations and energy assets", icon: "Lock" },
    { n: 28, href: "/reliability", title: "Reliability and Operational Safety", purpose: "Grid reliability, pipeline and worker safety", icon: "HardHat" },
    { n: 29, href: "/incidents", title: "Incident Intelligence", purpose: "Blackouts, cyber attacks and accidents: lessons", icon: "History" },
    { n: 30, href: "/regulations", title: "Regulatory Intelligence", purpose: "Laws, FERC orders, NERC standards and guidance", icon: "Scale" },
    { n: 31, href: "/emergency", title: "Emergency Preparedness", purpose: "Outage response, restoration and mutual assistance", icon: "Siren" },
    { n: 32, href: "/resilience", title: "Resilience Intelligence", purpose: "Business and operational resilience", icon: "LifeBuoy" },
  ]},
  { key: "research", title: "Research and Simulation", blurb: "Experiment with fictional energy systems and follow the research.", modules: [
    { n: 33, href: "/simulation", title: "Simulation Laboratory", purpose: "Synthetic grid and fuel-supply simulations", icon: "Activity" },
    { n: 34, href: "/research", title: "Research Intelligence", purpose: "Papers, reports and scientific developments", icon: "BookOpen" },
    { n: 35, href: "/emerging-tech", title: "Emerging Technologies", purpose: "SMRs, long-duration storage, hydrogen and AI", icon: "Rocket" },
  ]},
  { key: "learn", title: "Learn", blurb: "Courses, quizzes and things to share.", modules: [
    { n: 36, href: "/academy", title: "Learning Academy", purpose: "Interactive energy courses", icon: "GraduationCap" },
    { n: 37, href: "/reports", title: "Reports and Sharing", purpose: "Publish and export educational insights", icon: "FileText" },
  ]},
  { key: "data", title: "Data and Administration", blurb: "Where every number comes from, and how it is reviewed.", modules: [
    { n: 38, href: "/data", title: "Data and Methodology", purpose: "Dataset sources, definitions and limitations", icon: "Database" },
  ]},
];

export const EXTRA_LINKS = [
  { href: "/assistant", title: "Energy Intelligence Assistant", purpose: "Ask questions answered from Atlas content", icon: "MessagesSquare" },
  { href: "/assessment", title: "Security Maturity Self-Assessment", purpose: "Private, voluntary organisational self-assessment", icon: "ClipboardCheck" },
];

export const ALL_MODULES: Module[] = NAV.flatMap((g) => g.modules);

export function findModule(pathname: string): { group: NavGroup; module: Module } | null {
  let best: { group: NavGroup; module: Module } | null = null;
  for (const group of NAV) for (const module of group.modules) {
    if (pathname === module.href || pathname.startsWith(module.href + "/")) {
      if (!best || module.href.length > best.module.href.length) best = { group, module };
    }
  }
  return best;
}
