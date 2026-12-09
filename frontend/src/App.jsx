import { useEffect, useState } from "react";
import {
  ArrowDown,
  ArrowRight,
  Check,
  CheckCircle2,
  Circle,
  Download,
  FileType,
  LoaderCircle,
  Search,
  ShieldCheck,
  Sparkles,
  XCircle,
} from "lucide-react";

import { executeResearch } from "./services/research";

const agents = [
  {
    name: "Research Planner",
    description: "Creating the research strategy",
  },
  {
    name: "Market Research",
    description: "Exploring market trends and opportunities",
  },
  {
    name: "Technology Research",
    description: "Analysing technologies and frameworks",
  },
  {
    name: "Competition Research",
    description: "Investigating competitors",
  },
  {
    name: "Verification & Analysis",
    description: "Checking claims and evidence",
  },
  {
    name: "Report Writer",
    description: "Preparing the final report",
  },
];

const examplePrompts = [
  "Analyse AI agent frameworks market in detail",
  "Research the future of enterprise AI",
  "Compare leading RAG architectures",
];

const formatOptions = [
  { id: "markdown", label: "Markdown" },
  { id: "pdf", label: "PDF" },
  { id: "pptx", label: "PowerPoint" },
];

function AgentStatus({ status }) {
  if (status === "completed") {
    return (
      <div className="flex items-center gap-2 text-sm text-emerald-400">
        <CheckCircle2 size={15} />
        Completed
      </div>
    );
  }

  if (status === "running") {
    return (
      <div className="flex items-center gap-2 text-sm text-blue-400">
        <LoaderCircle size={15} className="animate-spin" />
        Running
      </div>
    );
  }

  if (status === "failed") {
    return (
      <div className="flex items-center gap-2 text-sm text-red-400">
        <XCircle size={15} />
        Failed
      </div>
    );
  }

  if (status === "cancelled") {
    return (
      <div className="flex items-center gap-2 text-sm text-slate-500">
        <Circle size={13} />
        Cancelled
      </div>
    );
  }

  return (
    <div className="flex items-center gap-2 text-sm text-slate-500">
      <Circle size={13} />
      Waiting
    </div>
  );
}

function AgentIcon({ status }) {
  if (status === "completed") {
    return (
      <div className="flex h-9 w-9 items-center justify-center rounded-full border border-emerald-500/30 bg-emerald-500/10 text-emerald-400">
        <Check size={17} />
      </div>
    );
  }

  if (status === "running") {
    return (
      <div className="flex h-9 w-9 items-center justify-center rounded-full border border-blue-500/40 bg-blue-500/10 text-blue-400">
        <LoaderCircle size={18} className="animate-spin" />
      </div>
    );
  }

  if (status === "failed") {
    return (
      <div className="flex h-9 w-9 items-center justify-center rounded-full border border-red-500/30 bg-red-500/10 text-red-400">
        <XCircle size={17} />
      </div>
    );
  }

  return (
    <div className="flex h-9 w-9 items-center justify-center rounded-full border border-blue-500/20 bg-blue-500/5">
      <Circle size={15} className="text-blue-400/70" />
    </div>
  );
}

export default function App() {
  const [objective, setObjective] = useState("");
  const [selectedFormats, setSelectedFormats] = useState(["markdown", "pdf"]);
  const [researchStarted, setResearchStarted] = useState(false);
  const [agentStatuses, setAgentStatuses] = useState(() =>
    Object.fromEntries(agents.map((agent) => [agent.name, "waiting"])),
  );
  const [reportVisible, setReportVisible] = useState(false);

  const [isLoading, setIsLoading] = useState(false);
  const [researchResult, setResearchResult] = useState(null);
  const [error, setError] = useState(null);

  const completedAgents = Object.values(agentStatuses).filter(
    (status) => status === "completed",
  ).length;

  const isCompleted = completedAgents === agents.length;
  const isRunning = isLoading;

  // Scroll to the top after the results view has rendered
  useEffect(() => {
    if (!reportVisible) return;

    requestAnimationFrame(() => {
      window.scrollTo({
        top: 0,
        behavior: "instant",
      });
    });
  }, [reportVisible]);

  // Scroll to agent execution when research starts
  useEffect(() => {
    if (!researchStarted) return;

    requestAnimationFrame(() => {
      document.getElementById("agent-execution")?.scrollIntoView({
        behavior: "smooth",
        block: "start",
      });
    });
  }, [researchStarted]);

  // Return to the initial research view
  const handleGoHome = () => {
    setObjective("");
    setSelectedFormats(["markdown", "pdf"]);
    setResearchStarted(false);
    setAgentStatuses(
      Object.fromEntries(agents.map((agent) => [agent.name, "waiting"])),
    );
    setReportVisible(false);
    setResearchResult(null);
    setError(null);

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  // Toggle output formats
  const toggleFormat = (format) => {
    setSelectedFormats((current) =>
      current.includes(format)
        ? current.filter((item) => item !== format)
        : [...current, format],
    );
  };

  // Start research
  async function startResearch() {
    if (objective.trim().length < 10 || selectedFormats.length === 0) {
      return;
    }

    setError(null);
    setResearchResult(null);
    setResearchStarted(true);
    setAgentStatuses(
      Object.fromEntries(agents.map((agent) => [agent.name, "waiting"])),
    );
    setReportVisible(false);
    setIsLoading(true);

    try {
      const result = await executeResearch(
        objective,
        selectedFormats,
        (event) => {
          if (
            event.event !== "agent_started" &&
            event.event !== "agent_completed" &&
            event.event !== "agent_failed" &&
            event.event !== "agent_cancelled"
          ) {
            return;
          }

          const agentName =
            event.data.agent === "Competitor Research"
              ? "Competition Research"
              : event.data.agent;

          setAgentStatuses((current) => ({
            ...current,
            [agentName]: event.data.status,
          }));
        },
      );

      setResearchResult(result);
      setReportVisible(true);
    } catch (err) {
      console.error("Research execution failed:", err);

      setError(
        "An unexpected error occurred while processing your research. Please try again.",
      );
      setResearchStarted(false);
    } finally {
      setIsLoading(false);
    }
  }

  // Use example prompt
  const useExample = (prompt) => {
    if (isRunning) return;
    setObjective(prompt);
  };

  // Get agent status
  const getAgentStatus = (index) => {
    return agentStatuses[agents[index].name] ?? "waiting";
  };

  return (
    <div className="min-h-screen bg-[#080E19] text-slate-100">
      {/* Background */}
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute -top-72 left-1/2 h-[600px] w-[900px] -translate-x-1/2 rounded-full bg-blue-600/[0.07] blur-[140px]" />
      </div>

      {/* Header / Navbar */}
      <header className="relative z-10 border-b border-white/[0.07]">
        <div className="mx-auto flex h-20 max-w-6xl items-center justify-between px-6">
          <button
            type="button"
            onClick={handleGoHome}
            aria-label="Return to the research homepage"
            className="text-md font-medium tracking-tight transition-opacity hover:opacity-80 cursor-pointer"
          >
            AI Research <span className="text-slate-500">Intelligence</span>
          </button>

          <div className="flex items-center gap-2 text-xs text-slate-500">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
            Research platform
          </div>
        </div>
      </header>

      <main className="relative z-10 mx-auto max-w-3xl px-6 pb-8">
        {!reportVisible && (
          <>
            {/* Research input */}
            <section className="pb-12 pt-16 text-center">
              <h1 className="mx-auto max-w-2xl text-4xl font-semibold leading-tight tracking-tight sm:text-5xl">
                {" "}
                Transform research into <br />{" "}
                <span className="text-blue-400">intelligence.</span>{" "}
              </h1>

              <p className="mx-auto mt-5 max-w-xl text-base leading-7 text-slate-400">
                AI-powered research to help businesses make smarter decisions
                through specialised agents and actionable insights.
              </p>

              {/* Research form */}
              <div className="mt-10 rounded-2xl border border-white/[0.09] bg-[#0D1626]/90 p-5 shadow-2xl shadow-black/20 sm:p-7">
                <label
                  htmlFor="objective"
                  className="mb-3 block text-sm font-medium text-slate-200"
                >
                  What would you like to research?
                </label>

                <textarea
                  id="objective"
                  value={objective}
                  onChange={(event) => setObjective(event.target.value)}
                  disabled={isRunning}
                  placeholder="Describe your research objective..."
                  rows={4}
                  className="w-full resize-none rounded-xl border border-white/[0.08] bg-[#080E19] p-4 text-sm leading-6 text-slate-100 outline-none transition placeholder:text-slate-600 focus:border-blue-500/50 disabled:cursor-not-allowed disabled:opacity-60"
                />

                {/* Output formats + Start research */}
                <div className="mt-6 flex flex-wrap items-end justify-between gap-4">
                  <div>
                    <p className="mb-3 text-xs font-medium uppercase tracking-wider text-slate-500">
                      Output formats
                    </p>

                    <div className="flex flex-wrap gap-2">
                      {formatOptions.map((format) => {
                        const selected = selectedFormats.includes(format.id);

                        return (
                          <button
                            key={format.id}
                            type="button"
                            disabled={isRunning}
                            onClick={() => toggleFormat(format.id)}
                            aria-pressed={selected}
                            className={`rounded-lg border px-4 py-2.5 text-sm transition cursor-pointer ${
                              selected
                                ? "border-blue-500/40 bg-blue-500/10 text-blue-300"
                                : "border-white/[0.08] bg-white/[0.02] text-slate-400 hover:border-white/20"
                            } disabled:cursor-not-allowed disabled:opacity-60`}
                          >
                            <span className="flex items-center gap-2">
                              {selected && <Check size={14} />}
                              {format.label}
                            </span>
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  <button
                    type="button"
                    onClick={startResearch}
                    disabled={
                      isRunning ||
                      objective.trim().length < 10 ||
                      selectedFormats.length === 0
                    }
                    className="ml-auto flex w-fit items-center justify-center gap-2 rounded-xl bg-blue-600 px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-blue-500 cursor-pointer disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    {isRunning ? (
                      <>
                        <LoaderCircle size={17} className="animate-spin" />
                        Research in progress
                      </>
                    ) : (
                      <>
                        <Search size={17} />
                        Start research
                        <ArrowRight size={16} />
                      </>
                    )}
                  </button>
                </div>
              </div>
              {error && (
                <div role="alert" className="mt-4 text-sm text-red-400">
                  {error}
                </div>
              )}

              {/* Example prompts */}
              {!isRunning && (
                <div className="mt-7">
                  <p className="mb-3 text-xs text-slate-500">Try an example:</p>

                  <div className="flex flex-wrap justify-center gap-2">
                    {examplePrompts.map((prompt) => (
                      <button
                        key={prompt}
                        type="button"
                        onClick={() => useExample(prompt)}
                        className="rounded-full border border-white/[0.07] px-3 py-2 text-xs text-slate-400 transition hover:border-blue-500/30 hover:text-blue-300 cursor-pointer"
                      >
                        {prompt}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {/* Platform features */}
              {!researchStarted && (
                <div className="mt-10 flex flex-wrap justify-center gap-x-6 gap-y-3 text-xs text-slate-500">
                  <span className="flex items-center gap-2">
                    <ShieldCheck size={14} className="text-blue-400" />
                    Evidence-driven research
                  </span>

                  <span className="flex items-center gap-2">
                    <Sparkles size={14} className="text-blue-400" />
                    Multi-agent workflow
                  </span>
                </div>
              )}
            </section>

            {/* Agent execution - same view */}
            {researchStarted && (
              <section
                id="agent-execution"
                className="scroll-mt-10 border-t border-white/[0.09] pt-14 pb-12"
              >
                <div className="mb-10">
                  <div className="mb-4 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.15em] text-blue-400">
                    {isCompleted ? (
                      <CheckCircle2 size={15} className="text-emerald-400" />
                    ) : (
                      <LoaderCircle size={15} className="animate-spin" />
                    )}

                    {isCompleted ? "Workflow completed" : "Research workflow"}
                  </div>

                  <h2 className="text-2xl font-semibold tracking-tight">
                    {isCompleted ? "Research completed" : "Research execution"}
                  </h2>

                  <p className="mt-3 text-sm leading-6 text-slate-400">
                    {objective}
                  </p>
                </div>

                {/* Agent activity */}
                <div className="mb-5 flex items-center justify-between">
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Agent activity
                  </h3>

                  <span className="text-xs tabular-nums text-slate-500">
                    {completedAgents} / {agents.length} completed
                  </span>
                </div>

                {/* Progress bar */}
                <div className="mb-8 h-1 overflow-hidden rounded-full bg-white/[0.06]">
                  <div
                    className="h-full rounded-full bg-blue-500 transition-all duration-700"
                    style={{
                      width: `${(completedAgents / agents.length) * 100}%`,
                    }}
                  />
                </div>

                {/* Agents list */}
                <div className="space-y-7">
                  {agents.map((agent, index) => {
                    const status = getAgentStatus(index);

                    return (
                      <div key={agent.name} className="flex items-center gap-4">
                        <AgentIcon status={status} />

                        <div className="min-w-0 flex-1">
                          <p className="text-sm font-semibold text-slate-200">
                            {agent.name}
                          </p>

                          <p className="mt-1 text-xs text-slate-500">
                            {agent.description}
                          </p>
                        </div>

                        <div className="shrink-0">
                          <AgentStatus status={status} />
                        </div>
                      </div>
                    );
                  })}
                </div>

                {!isCompleted && (
                  <div className="mt-9 flex items-center gap-2 border-t border-white/[0.08] pt-6 text-xs text-slate-500">
                    <ArrowDown size={14} className="text-blue-400" />
                    Follow the workflow as each agent completes its task.
                  </div>
                )}
              </section>
            )}
          </>
        )}

        {/* ===================================== */}
        {/* VIEW 2 - RESULTS / DOWNLOADS */}
        {/* ===================================== */}

        {reportVisible && (
          <section className="mx-auto max-w-2xl pb-20 pt-16">
            {/* Completion header */}
            <div className="mb-10">
              <div className="mb-5 flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.15em] text-emerald-400">
                <CheckCircle2 size={15} />
                Research completed
              </div>

              <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">
                Your research is ready.
              </h1>

              <p className="mt-4 text-sm leading-6 text-slate-400">
                All six specialised agents have completed their tasks. Your
                selected research outputs are ready.
              </p>
            </div>

            {/* Research summary */}
            <div className="rounded-2xl border border-white/[0.09] bg-[#0D1626]/80 p-6">
              <p className="mb-4 text-xs font-semibold uppercase tracking-wider text-slate-500">
                Research objective
              </p>

              <p className="text-sm font-medium leading-6 text-slate-200">
                {objective}
              </p>

              <div className="my-6 border-t border-white/[0.09]" />

              <div className="flex items-center gap-2 text-xs font-medium text-emerald-400">
                <CheckCircle2 size={15} />
                {agents.length} of {agents.length} agents completed
              </div>
            </div>

            {/* Generated documents */}
            <div className="mt-12">
              <div className="mb-6">
                <h2 className="text-lg font-semibold tracking-tight">
                  Generated documents
                </h2>

                <p className="mt-2 text-sm text-slate-400">
                  Download your research in the selected formats.
                </p>
              </div>

              <div className="space-y-3">
                {researchResult?.generated_files?.map((file) => {
                  const option = formatOptions.find(
                    (item) => item.id === file.format,
                  );

                  return (
                    <div
                      key={file.format}
                      className="flex items-center justify-between gap-4 rounded-xl border border-white/[0.09] bg-[#0D1626]/80 p-4"
                    >
                      <div className="flex min-w-0 items-center gap-3">
                        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-500/10 text-blue-400">
                          <FileType size={19} />
                        </div>

                        <div className="min-w-0">
                          <p className="truncate text-sm font-semibold text-slate-200">
                            {file.filename}
                          </p>

                          <p className="mt-1 text-xs text-slate-500">
                            {option?.label ?? file.format} document
                          </p>
                        </div>
                      </div>

                      <a
                        href={`${import.meta.env.VITE_API_URL}${file.download_url}`}
                        download={file.filename}
                        className="flex shrink-0 items-center gap-2 rounded-lg border border-white/[0.08] px-3 py-2 text-xs text-slate-300 transition hover:border-blue-500/40 hover:bg-blue-500/10 hover:text-blue-300"
                      >
                        <Download size={14} />
                        Download
                      </a>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Start another research */}
            <button
              type="button"
              onClick={handleGoHome}
              className="mt-10 ml-auto flex items-center justify-center gap-2 rounded-xl border border-blue-500/30 bg-blue-600 px-5 py-3.5 text-sm font-medium text-white transition-all duration-200 hover:bg-blue-500 cursor-pointer"
            >
              <Search size={16} />
              Start new research
              <ArrowRight size={16} />
            </button>
          </section>
        )}
      </main>
    </div>
  );
}
