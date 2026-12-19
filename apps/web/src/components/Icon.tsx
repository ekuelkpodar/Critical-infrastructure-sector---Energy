import {
  Activity, Atom, BarChart3, BatteryCharging, BookOpen, Building2, ClipboardCheck, Cpu, Database, Factory, FileText, Flame, Fuel, GitBranch,
  GraduationCap, HardHat, History, Landmark, Layers, LayoutDashboard, Leaf, LifeBuoy, Lock, Map, MessagesSquare, Mountain, Network, Pickaxe, Rocket,
  Scale, Share2, ShieldAlert, ShieldCheck, Ship, Siren, Sparkles, Sun, TrendingUp, Waypoints, Wind, Workflow, Zap, Circle, type LucideIcon,
} from "lucide-react";

const ICONS: Record<string, LucideIcon> = {
  Activity, Atom, BarChart3, BatteryCharging, BookOpen, Building2, ClipboardCheck, Cpu, Database, Factory, FileText, Flame, Fuel, GitBranch,
  GraduationCap, HardHat, History, Landmark, Layers, LayoutDashboard, Leaf, LifeBuoy, Lock, Map, MessagesSquare, Mountain, Network, Pickaxe, Rocket,
  Scale, Share2, ShieldAlert, ShieldCheck, Ship, Siren, Sparkles, Sun, TrendingUp, Waypoints, Wind, Workflow, Zap,
};

export function Icon({ name, size = 16, className }: { name: string; size?: number; className?: string }) {
  const C = ICONS[name] ?? Circle;
  return <C size={size} className={className} aria-hidden />;
}
