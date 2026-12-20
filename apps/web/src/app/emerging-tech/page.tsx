import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Emerging Technologies", description: "Technologies shaping the future energy system: small modular reactors, long-duration storage, clean hydrogen, carbon capture, dynamic line rating, AI for grid operations and more." };
export default function Page() {
  return <Library href="/emerging-tech" table="technologies" title="Emerging Technologies" noun="technologies" filter={(i) => i.category === "Emerging technologies"} facets={[]}
    description="Where the energy system is heading: new generation, storage, grid and digital technologies, with what each could change and what still has to be proven."
    notice={<Callout title="Maturity varies">These technologies are at different stages, from commercial to experimental. Profiles describe potential and open questions and are not forecasts or investment advice.</Callout>} />;
}
