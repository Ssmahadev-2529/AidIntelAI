import React, { useEffect, useRef } from "react";
import Plotly from "plotly.js-dist-min";
import { useFilters } from "../hooks/useFilters";

interface PlotlyChartProps {
  data: Plotly.Data[];
  layout?: Partial<Plotly.Layout>;
  height?: number;
  className?: string;
}

const INST_COLORS_LIGHT = ["#2f5e4e", "#1c1c1c", "#b7791f", "#9b2c2c", "#5a5955"];
const INST_COLORS_DARK = ["#8fa68e", "#e6e3da", "#d69e2e", "#e57373", "#9a9b96"];

export const PlotlyChart: React.FC<PlotlyChartProps> = ({
  data,
  layout = {},
  height = 360,
  className = "",
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const { darkMode } = useFilters();

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const mergedLayout: Partial<Plotly.Layout> = {
      autosize: true,
      height,
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "rgba(0,0,0,0)",
      colorway: darkMode ? INST_COLORS_DARK : INST_COLORS_LIGHT,
      font: {
        color: darkMode ? "#f1f1ef" : "#1c1c1c",
        family: '"Reddit Sans", system-ui, sans-serif',
        size: 13,
      },
      margin: { t: 28, r: 20, b: 52, l: 64, ...(layout.margin || {}) },
      xaxis: {
        gridcolor: darkMode ? "rgba(241,241,239,0.08)" : "rgba(28,28,28,0.08)",
        zerolinecolor: darkMode ? "rgba(241,241,239,0.2)" : "rgba(28,28,28,0.2)",
        ...(layout.xaxis || {}),
      },
      yaxis: {
        gridcolor: darkMode ? "rgba(241,241,239,0.08)" : "rgba(28,28,28,0.08)",
        zerolinecolor: darkMode ? "rgba(241,241,239,0.2)" : "rgba(28,28,28,0.2)",
        ...(layout.yaxis || {}),
      },
      legend: {
        orientation: "h",
        y: -0.22,
        ...(layout.legend || {}),
      },
      ...layout,
    };

    Plotly.react(el, data, mergedLayout, {
      responsive: true,
      displaylogo: false,
      modeBarButtonsToRemove: ["lasso2d", "select2d"],
    });

    const handleResize = () => {
      if (containerRef.current) {
        Plotly.Plots.resize(containerRef.current);
      }
    };
    window.addEventListener("resize", handleResize);
    return () => {
      window.removeEventListener("resize", handleResize);
    };
  }, [data, layout, height, darkMode]);

  useEffect(() => {
    const el = containerRef.current;
    return () => {
      if (el) Plotly.purge(el);
    };
  }, []);

  return <div ref={containerRef} className={`w-full ${className}`} style={{ minHeight: height }} />;
};
