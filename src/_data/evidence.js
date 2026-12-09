// Labels that say what kind of evidence a figure or number is.
// "physical" = real hardware or test data; plain = analysis or design; "planned" = not done yet.
export default {
  built: { label: "Built", cls: "physical" },
  machined: { label: "Machined part", cls: "physical" },
  measured: { label: "Measured", cls: "physical" },
  photo: { label: "Photo", cls: "physical" },
  video: { label: "Video, real speed", cls: "physical" },
  team: { label: "Team result", cls: "physical" },
  calc: { label: "Hand calculation", cls: "" },
  model: { label: "Analytical model", cls: "" },
  fea: { label: "FEA", cls: "" },
  cad: { label: "CAD", cls: "" },
  drawing: { label: "Drawing", cls: "" },
  sim: { label: "Simulation", cls: "" },
  software: { label: "Software", cls: "" },
  planned: { label: "Next step", cls: "planned" },
};
