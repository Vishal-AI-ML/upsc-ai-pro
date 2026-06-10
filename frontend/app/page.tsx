"use client";

import { useState } from "react";
import Sidebar from "@/components/Sidebar";
import ChatWindow from "@/components/ChatWindow";
import PlannerView from "@/components/PlannerView";
import CurrentAffairsView from "@/components/CurrentAffairsView";
import EvaluatorView from "@/components/EvaluatorView";
import PYQView from "@/components/PYQView";

export type ViewType = "mentor" | "planner" | "current-affairs" | "evaluator" | "pyq";

export default function Home() {
  const [activeView, setActiveView] = useState<ViewType>("mentor");

  return (
    <div className="flex h-screen bg-[var(--background)]">
      <Sidebar activeView={activeView} setActiveView={setActiveView} />
      
      <main className="flex-1 flex flex-col overflow-hidden">
        {activeView === "mentor" && <ChatWindow />}
        {activeView === "planner" && <PlannerView />}
        {activeView === "current-affairs" && <CurrentAffairsView />}
        {activeView === "evaluator" && <EvaluatorView />}
        {activeView === "pyq" && <PYQView />}
      </main>
    </div>
  );
}
