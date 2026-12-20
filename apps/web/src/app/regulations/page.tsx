import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";

export const metadata: Metadata = { title: "Regulatory Intelligence", description: "Laws, regulations, programs, standards and guidance relevant to the energy sector - FERC orders, NERC reliability and CIP standards, NRC, PHMSA and TSA requirements, laws and voluntary frameworks - each with its current status, issuing authority and official source." };
const TYPES = [["law", "Law"], ["regulation", "Regulation"], ["program", "Program"], ["voluntary_standard", "Voluntary standard"], ["guidance", "Guidance"]];
export default function Page() {
  return <Library href="/regulations" table="regulatory_documents" title="Regulatory Intelligence" noun="documents" metaKeys={[{ key: "issuing_authority", tone: "neutral" }]}
    facets={[{ key: "doc_type", label: "Type", values: TYPES.map(([value, label]) => ({ value, label })) }, { key: "category", label: "Area" }]}
    description="The laws, regulations, programs, voluntary standards and guidance that shape energy reliability, safety, security and markets. Every entry records its current status and when that status was last verified."
    notice={<>
      <Callout title="Who regulates what">Electric reliability and grid cybersecurity in the bulk power system: FERC and NERC (mandatory standards under Federal Power Act section 215). Nuclear plant safety and security: NRC. Pipeline safety: PHMSA; pipeline security: TSA. Distribution utilities and retail rates: mainly state commissions. Every entry records its legal status and the date it was last verified.</Callout>
      <Callout tone="caution" title="Not legal advice">Summaries are educational. Standards are described, not reproduced. Nothing in the Atlas determines whether an organisation complies with any requirement.</Callout>
    </>} />;
}
