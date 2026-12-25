// Furo uses the same sidebar for desktop navigation and the mobile drawer.
async function addVersionSelector() {
  const brand = document.querySelector(".sidebar-brand");
  if (!brand) return;

  const response = await fetch("/versions.json", {cache: "no-cache"});
  if (!response.ok) return;
  const projects = await response.json();
  const versions = Object.values(projects).find(entries =>
    entries.some(entry => location.pathname.startsWith(entry.path))
  );
  if (!versions) return;
  const current = versions.find(entry => location.pathname.startsWith(entry.path));
  const page = location.pathname.slice(current.path.length);

  const label = document.createElement("label");
  label.className = "manual-version";
  label.textContent = "Documentation version";
  const select = document.createElement("select");
  for (const entry of versions) {
    const active = entry === current;
    select.add(new Option(entry.label, entry.path, active, active));
  }
  select.disabled = versions.length === 1;
  label.append(select);
  brand.after(label);

  select.addEventListener("change", async () => {
    const root = select.value;
    select.value = current.path; // Keep history navigation in sync.
    if (root === current.path) return;
    if (page && page !== "index.html") {
      try {
        const result = await fetch(root + page, {method: "HEAD"});
        if (result.ok) {
          location.assign(root + page + location.search + location.hash);
          return;
        }
      } catch {
        // The page may have been removed or renamed between releases.
      }
    }
    location.assign(root + (page && page !== "index.html" ? "" : location.hash));
  });
}

addVersionSelector().catch(error => console.warn("Documentation versions unavailable", error));
