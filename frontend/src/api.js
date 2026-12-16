const basisUrl = "/api";

async function haalOp(endpoint) {
  const response = await fetch(`${basisUrl}${endpoint}`);

  if (!response.ok) {
    throw new Error(`API-fout: ${response.status}`);
  }

  return response.json();
}

export async function haalStatistieken() {
  return haalOp("/statistieken");
}

export async function haalTrends() {
  const data = await haalOp("/trends?periode_type=jaar");

  return Array.isArray(data) ? data : data.resultaten || data.trends || [];
}

export async function haalImportgeschiedenis() {
  const data = await haalOp("/importgeschiedenis");

  return Array.isArray(data)
    ? data
    : data.imports || data.resultaten || [];
}