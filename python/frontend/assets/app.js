// 配置 API 根地址，可通过 window.COALMIX_API_BASE 在部署时覆盖
const API_BASE = window.COALMIX_API_BASE || "/api/v1";

function $(selector) {
  return document.querySelector(selector);
}

function $all(selector) {
  return Array.from(document.querySelectorAll(selector));
}

function setText(id, value) {
  const el = typeof id === "string" ? document.getElementById(id) : id;
  if (el) el.textContent = value != null ? String(value) : "";
}

function show(el) {
  el.classList.remove("hidden");
}

function hide(el) {
  el.classList.add("hidden");
}

async function apiPost(path, body) {
  const resp = await fetch(API_BASE + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  let data;
  try {
    data = await resp.json();
  } catch (_) {
    throw new Error("无法解析服务器返回的数据");
  }

  if (!resp.ok) {
    const detail = data && (data.detail || data.message || data.error);
    throw new Error(detail || `请求失败（${resp.status}）`);
  }

  return data;
}

function initTabs() {
  const buttons = $all(".tab-button");
  const panels = $all(".tab-panel");

  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-target");
      buttons.forEach((b) => b.classList.remove("active"));
      panels.forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      const panel = document.getElementById(targetId);
      if (panel) panel.classList.add("active");
    });
  });
}

// ────────────────────────────────────────────
// 配煤计算
// ────────────────────────────────────────────

function createCoalRow(index) {
  const div = document.createElement("div");
  div.className = "coal-row";
  div.dataset.index = String(index);

  div.innerHTML = `
    <div class="coal-row-header">
      <span class="coal-row-title">煤种 <span class="coal-index">${index}</span></span>
      <button type="button" class="btn-icon remove-coal-btn" title="删除该煤种">&times;</button>
    </div>
    <div class="coal-row-body">
      <div class="coal-group-title">基本信息</div>
      <div class="form-row form-row-inline">
        <div>
          <label>名称</label>
          <input type="text" class="coal-name" placeholder="例如：神华煤" />
        </div>
        <div>
          <label>配比 (%)</label>
          <input type="number" step="0.01" class="coal-ratio" required />
        </div>
      </div>
      <div class="coal-group-title">工业分析 / 发热量</div>
      <div class="form-row">
        <label>Mad (%)</label>
        <input type="number" step="0.01" class="coal-mad" />
      </div>
      <div class="form-row">
        <label>Ad (%)</label>
        <input type="number" step="0.01" class="coal-ad" />
      </div>
      <div class="form-row">
        <label>Vdaf (%)</label>
        <input type="number" step="0.01" class="coal-vdaf" />
      </div>
      <div class="form-row">
        <label>Mt (%)</label>
        <input type="number" step="0.01" class="coal-mt" />
      </div>
      <div class="form-row">
        <label>Qnet,ad (MJ/kg)</label>
        <input type="number" step="0.01" class="coal-qnet-ad" />
      </div>
      <div class="coal-group-title">元素分析</div>
      <div class="form-row">
        <label>C-ad (%)</label>
        <input type="number" step="0.01" class="coal-c-ad" />
      </div>
      <div class="form-row">
        <label>H-ad (%)</label>
        <input type="number" step="0.01" class="coal-h-ad" />
      </div>
      <div class="form-row">
        <label>O-ad (%)</label>
        <input type="number" step="0.01" class="coal-o-ad" />
      </div>
      <div class="form-row">
        <label>N-ad (%)</label>
        <input type="number" step="0.01" class="coal-n-ad" />
      </div>
      <div class="form-row">
        <label>S-d (%)</label>
        <input type="number" step="0.01" class="coal-s-d" />
      </div>
      <div class="coal-group-title">灰组成（%）</div>
      <div class="form-row">
        <label>Fe2O3 (%)</label>
        <input type="number" step="0.01" class="coal-fe2o3" />
      </div>
      <div class="form-row">
        <label>SiO2 (%)</label>
        <input type="number" step="0.01" class="coal-sio2" />
      </div>
      <div class="form-row">
        <label>Al2O3 (%)</label>
        <input type="number" step="0.01" class="coal-al2o3" />
      </div>
      <div class="form-row">
        <label>CaO (%)</label>
        <input type="number" step="0.01" class="coal-cao" />
      </div>
      <div class="form-row">
        <label>Na2O (%)</label>
        <input type="number" step="0.01" class="coal-na2o" />
      </div>
      <div class="form-row">
        <label>K2O (%)</label>
        <input type="number" step="0.01" class="coal-k2o" />
      </div>
      <div class="form-row">
        <label>MgO (%)</label>
        <input type="number" step="0.01" class="coal-mgo" />
      </div>
      <div class="form-row">
        <label>SO3 (%)</label>
        <input type="number" step="0.01" class="coal-so3" />
      </div>
      <div class="form-row">
        <label>TiO2 (%)</label>
        <input type="number" step="0.01" class="coal-tio2" />
      </div>
      <div class="form-row">
        <label>P2O5 (%)</label>
        <input type="number" step="0.01" class="coal-p2o5" />
      </div>
      <div class="form-row">
        <label>MnO (%)</label>
        <input type="number" step="0.01" class="coal-mno" />
      </div>
      <div class="coal-group-title">灰熔点（℃）</div>
      <div class="form-row">
        <label>DT (℃)</label>
        <input type="number" step="0.1" class="coal-dt" />
      </div>
      <div class="form-row">
        <label>ST (℃)</label>
        <input type="number" step="0.1" class="coal-st" />
      </div>
      <div class="form-row">
        <label>HT (℃)</label>
        <input type="number" step="0.1" class="coal-ht" />
      </div>
      <div class="form-row">
        <label>FT (℃)</label>
        <input type="number" step="0.1" class="coal-ft" />
      </div>
    </div>
  `;

  return div;
}

function renumberCoalRows() {
  const rows = $all("#coal-list .coal-row");
  rows.forEach((row, idx) => {
    const i = idx + 1;
    row.dataset.index = String(i);
    const span = row.querySelector(".coal-index");
    if (span) span.textContent = String(i);
  });
}

function initBlendForm() {
  const coalList = $("#coal-list");
  const addBtn = $("#add-coal-btn");
  const form = $("#blend-form");
  const errorBox = $("#blend-error");
  const resultCard = $("#blend-result");
  const sectionsContainer = $("#blend-result-sections");
  const metaDiv = $("#blend-meta");

  function addCoalRow() {
    const count = $all("#coal-list .coal-row").length;
    if (count >= 5) return;
    const row = createCoalRow(count + 1);
    coalList.appendChild(row);
  }

  // 初始添加两行
  addCoalRow();
  addCoalRow();

  // 预填示例煤种参数，方便用户直接修改使用
  const initialRows = $all("#coal-list .coal-row");
  if (initialRows.length >= 2) {
    const row1 = initialRows[0];
    const row2 = initialRows[1];

    const setVal = (row, selector, value) => {
      const input = row.querySelector(selector);
      if (input) input.value = value;
    };

    // 煤种 1：示例神华煤
    setVal(row1, ".coal-name", "神华煤");
    setVal(row1, ".coal-mad", "8.5");
    setVal(row1, ".coal-ad", "10.2");
    setVal(row1, ".coal-vdaf", "35.6");
    setVal(row1, ".coal-mt", "11.0");
    setVal(row1, ".coal-qnet-ad", "24.5");
    setVal(row1, ".coal-c-ad", "65.3");
    setVal(row1, ".coal-h-ad", "4.2");
    setVal(row1, ".coal-o-ad", "8.9");
    setVal(row1, ".coal-n-ad", "1.4");
    setVal(row1, ".coal-s-d", "0.45");
    setVal(row1, ".coal-fe2o3", "5.7");
    setVal(row1, ".coal-sio2", "55.5");
    setVal(row1, ".coal-al2o3", "18.0");
    setVal(row1, ".coal-cao", "12.1");
    setVal(row1, ".coal-na2o", "1.2");
    setVal(row1, ".coal-k2o", "1.9");
    setVal(row1, ".coal-mgo", "1.1");
    setVal(row1, ".coal-so3", "2.0");
    setVal(row1, ".coal-tio2", "0.8");
    setVal(row1, ".coal-p2o5", "0.3");
    setVal(row1, ".coal-mno", "0.2");
    setVal(row1, ".coal-dt", "1200");
    setVal(row1, ".coal-st", "1250");
    setVal(row1, ".coal-ht", "1300");
    setVal(row1, ".coal-ft", "1350");
    setVal(row1, ".coal-ratio", "60");

    // 煤种 2：示例大同煤
    setVal(row2, ".coal-name", "大同煤");
    setVal(row2, ".coal-mad", "6.0");
    setVal(row2, ".coal-ad", "15.0");
    setVal(row2, ".coal-vdaf", "30.0");
    setVal(row2, ".coal-mt", "9.0");
    setVal(row2, ".coal-qnet-ad", "22.0");
    setVal(row2, ".coal-c-ad", "60.0");
    setVal(row2, ".coal-h-ad", "3.8");
    setVal(row2, ".coal-s-d", "0.80");
    setVal(row2, ".coal-o-ad", "9.5");
    setVal(row2, ".coal-n-ad", "1.3");
    setVal(row2, ".coal-fe2o3", "6.2");
    setVal(row2, ".coal-sio2", "52.0");
    setVal(row2, ".coal-al2o3", "19.0");
    setVal(row2, ".coal-cao", "11.5");
    setVal(row2, ".coal-na2o", "1.0");
    setVal(row2, ".coal-k2o", "2.1");
    setVal(row2, ".coal-mgo", "1.2");
    setVal(row2, ".coal-so3", "2.5");
    setVal(row2, ".coal-tio2", "0.9");
    setVal(row2, ".coal-p2o5", "0.35");
    setVal(row2, ".coal-mno", "0.22");
    setVal(row2, ".coal-dt", "1180");
    setVal(row2, ".coal-st", "1230");
    setVal(row2, ".coal-ht", "1280");
    setVal(row2, ".coal-ft", "1330");
    setVal(row2, ".coal-ratio", "40");
  }

  const blendNameInput = $("#blend-name");
  if (blendNameInput && !blendNameInput.value) {
    blendNameInput.value = "A+B混煤";
  }

  addBtn.addEventListener("click", () => {
    addCoalRow();
  });

  coalList.addEventListener("click", (e) => {
    const btn = e.target.closest(".remove-coal-btn");
    if (!btn) return;
    const rows = $all("#coal-list .coal-row");
    if (rows.length <= 2) return; // 保持至少两种煤
    const row = btn.closest(".coal-row");
    if (row) {
      row.remove();
      renumberCoalRows();
    }
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    hide(errorBox);
    hide(resultCard);
    errorBox.textContent = "";
    if (sectionsContainer) sectionsContainer.innerHTML = "";
    metaDiv.innerHTML = "";

    const rows = $all("#coal-list .coal-row");
    if (rows.length < 2) {
      errorBox.textContent = "请至少保留 2 种煤。";
      show(errorBox);
      return;
    }

    const items = [];
    let hasRatioError = false;

    rows.forEach((row) => {
      const getVal = (cls) => {
        const input = row.querySelector(cls);
        return input ? input.value.trim() : "";
      };

      const toNumber = (cls) => {
        const v = getVal(cls);
        if (v === "") return null;
        const n = parseFloat(v);
        return Number.isNaN(n) ? null : n;
      };

      const ratioInput = row.querySelector(".coal-ratio");
      const ratioVal = toNumber(".coal-ratio");

      ratioInput.classList.remove("input-invalid");
      if (ratioVal == null || ratioVal <= 0) {
        ratioInput.classList.add("input-invalid");
        hasRatioError = true;
      }

      const coal = {
        coal_name: getVal(".coal-name") || null,
        mad: toNumber(".coal-mad"),
        ad: toNumber(".coal-ad"),
        vdaf: toNumber(".coal-vdaf"),
        mt: toNumber(".coal-mt"),
        qnet_ad: toNumber(".coal-qnet-ad"),
        c_ad: toNumber(".coal-c-ad"),
        h_ad: toNumber(".coal-h-ad"),
        o_ad: toNumber(".coal-o-ad"),
        n_ad: toNumber(".coal-n-ad"),
        s_d: toNumber(".coal-s-d"),
        fe2o3: toNumber(".coal-fe2o3"),
        sio2: toNumber(".coal-sio2"),
        al2o3: toNumber(".coal-al2o3"),
        cao: toNumber(".coal-cao"),
        na2o: toNumber(".coal-na2o"),
        k2o: toNumber(".coal-k2o"),
        mgo: toNumber(".coal-mgo"),
        so3: toNumber(".coal-so3"),
        tio2: toNumber(".coal-tio2"),
        p2o5: toNumber(".coal-p2o5"),
        mno: toNumber(".coal-mno"),
        dt: toNumber(".coal-dt"),
        st: toNumber(".coal-st"),
        ht: toNumber(".coal-ht"),
        ft: toNumber(".coal-ft"),
      };

      items.push({
        coal,
        ratio: ratioVal || 0,
      });
    });

    if (hasRatioError) {
      errorBox.textContent = "请为每种煤填写大于 0 的配比（%）。";
      show(errorBox);
      return;
    }

    const blendName = $("#blend-name").value.trim() || null;

    const enableAsh = document.getElementById("enable-ash-fusion");
    const payload = {
      blend_name: blendName,
      items,
      enable_ash_fusion: !!(enableAsh && enableAsh.checked),
    };

    try {
      const data = await apiPost("/blend/calculate", payload);

      const { blend_name, ratios, coal_names, result } = data;
      const name = blend_name || "混合煤";
      const namesText = (coal_names || []).join(" / ");
      const ratioText = (ratios || []).join(" : ");

      metaDiv.innerHTML = `
        <p><strong>名称：</strong>${name}</p>
        <p><strong>煤种：</strong>${namesText}</p>
        <p><strong>归一化配比：</strong>${ratioText}</p>
      `;

      const groups = [
        {
          title: "工业分析 / 发热量",
          fields: [
            ["mad", "Mad (%)"],
            ["ad", "Ad (%)"],
            ["vdaf", "Vdaf (%)"],
            ["fcad", "FC-ad (%)"],
            ["mt", "Mt (%)"],
            ["qnet_ad", "Qnet,ad (MJ/kg)"],
            ["qgr_ad", "Qgr,ad (MJ/kg)"],
            ["qnet_ad_kcal", "Qnet,ad (kcal/kg)"],
          ],
        },
        {
          title: "元素分析",
          fields: [
            ["c_ad", "C-ad (%)"],
            ["h_ad", "H-ad (%)"],
            ["o_ad", "O-ad (%)"],
            ["n_ad", "N-ad (%)"],
            ["s_d", "S-d (%)"],
          ],
        },
        {
          title: "灰组成（%）",
          fields: [
            ["fe2o3", "Fe2O3"],
            ["sio2", "SiO2"],
            ["al2o3", "Al2O3"],
            ["cao", "CaO"],
            ["na2o", "Na2O"],
            ["k2o", "K2O"],
            ["mgo", "MgO"],
            ["so3", "SO3"],
            ["tio2", "TiO2"],
            ["p2o5", "P2O5"],
            ["mno", "MnO"],
          ],
        },
        {
          title: "灰熔点（℃）",
          fields: [
            ["dt", "DT (变形)"],
            ["st", "ST (软化)"],
            ["ht", "HT (半球)"],
            ["ft", "FT (流动)"],
          ],
        },
        {
          title: "其他",
          fields: [["hgi_rate", "HGI"]],
        },
      ];

      function fmtVal(v) {
        if (v == null || v === "") return null;
        if (typeof v === "number") return v.toFixed(2);
        return String(v);
      }

      groups.forEach((grp) => {
        const rows = grp.fields
          .map(([key, label]) => {
            const val = fmtVal(result[key]);
            if (val == null) return "";
            return `<div class="form-row result-row"><label>${label}</label><span class="result-value">${val}</span></div>`;
          })
          .filter(Boolean);
        if (rows.length === 0) return;
        const section = document.createElement("div");
        section.className = "result-section";
        section.innerHTML = `<div class="coal-group-title">${grp.title}</div><div class="result-section-body">${rows.join("")}</div>`;
        sectionsContainer.appendChild(section);
      });

      show(resultCard);
    } catch (err) {
      errorBox.textContent = err.message || String(err);
      show(errorBox);
    }
  });
}

// ────────────────────────────────────────────
// 灰熔点预测
// ────────────────────────────────────────────

function getCoalFromRow(row) {
  const getVal = (cls) => {
    const input = row.querySelector(cls);
    return input ? input.value.trim() : "";
  };
  const toNumber = (cls) => {
    const v = getVal(cls);
    if (v === "") return null;
    const n = parseFloat(v);
    return Number.isNaN(n) ? null : n;
  };
  return {
    coal_name: getVal(".coal-name") || null,
    mad: toNumber(".coal-mad"),
    ad: toNumber(".coal-ad"),
    vdaf: toNumber(".coal-vdaf"),
    mt: toNumber(".coal-mt"),
    qnet_ad: toNumber(".coal-qnet-ad"),
    c_ad: toNumber(".coal-c-ad"),
    h_ad: toNumber(".coal-h-ad"),
    o_ad: toNumber(".coal-o-ad"),
    n_ad: toNumber(".coal-n-ad"),
    s_d: toNumber(".coal-s-d"),
    fe2o3: toNumber(".coal-fe2o3"),
    sio2: toNumber(".coal-sio2"),
    al2o3: toNumber(".coal-al2o3"),
    cao: toNumber(".coal-cao"),
    na2o: toNumber(".coal-na2o"),
    k2o: toNumber(".coal-k2o"),
    mgo: toNumber(".coal-mgo"),
    so3: toNumber(".coal-so3"),
    tio2: toNumber(".coal-tio2"),
    p2o5: toNumber(".coal-p2o5"),
    mno: toNumber(".coal-mno"),
    dt: toNumber(".coal-dt"),
    st: toNumber(".coal-st"),
    ht: toNumber(".coal-ht"),
    ft: toNumber(".coal-ft"),
  };
}

function initAshFusionForm() {
  const errorBox = $("#ash-fusion-error");
  const resultCard = $("#ash-fusion-result");
  const btn1 = $("#ash-fusion-btn-1");
  const btn2 = $("#ash-fusion-btn-2");

  async function predictForRow(rowIndex) {
    hide(errorBox);
    hide(resultCard);
    errorBox.textContent = "";

    const rows = $all("#coal-list .coal-row");
    const row = rows[rowIndex];
    if (!row) {
      errorBox.textContent = "请先添加煤种 " + (rowIndex + 1) + "。";
      show(errorBox);
      return;
    }

    const coal = getCoalFromRow(row);
    const required = [
      "sio2", "al2o3", "fe2o3", "cao", "mgo", "so3", "tio2", "k2o", "na2o", "p2o5"
    ];
    const missing = required.filter((k) => coal[k] == null || coal[k] === "");
    if (missing.length) {
      errorBox.textContent = "灰熔点预测需要填写灰组成（SiO2、Al2O3、Fe2O3、CaO、MgO、SO3、TiO2、K2O、Na2O、P2O5），当前缺少：" + missing.join("、");
      show(errorBox);
      return;
    }

    try {
      const data = await apiPost("/ashFusion/predict", {
        coal,
        model: "SVR",
      });

      const name = (data.coal && data.coal.coal_name) || "煤种 " + (rowIndex + 1);
      setText("ash-fusion-coal-name", "煤种：" + name);
      setText("ash-result-dt", data.dt != null ? Number(data.dt).toFixed(0) : "—");
      setText("ash-result-st", data.st != null ? Number(data.st).toFixed(0) : "—");
      setText("ash-result-ht", data.ht != null ? Number(data.ht).toFixed(0) : "—");
      setText("ash-result-ft", data.ft != null ? Number(data.ft).toFixed(0) : "—");
      setText("ash-fusion-model-note", data.model ? "模型：" + data.model : "");

      const dtInput = row.querySelector(".coal-dt");
      const stInput = row.querySelector(".coal-st");
      const htInput = row.querySelector(".coal-ht");
      const ftInput = row.querySelector(".coal-ft");
      if (dtInput && data.dt != null) dtInput.value = Number(data.dt).toFixed(0);
      if (stInput && data.st != null) stInput.value = Number(data.st).toFixed(0);
      if (htInput && data.ht != null) htInput.value = Number(data.ht).toFixed(0);
      if (ftInput && data.ft != null) ftInput.value = Number(data.ft).toFixed(0);

      show(resultCard);
    } catch (err) {
      errorBox.textContent = err.message || String(err);
      show(errorBox);
    }
  }

  if (btn1) {
    btn1.addEventListener("click", () => predictForRow(0));
  }
  if (btn2) {
    btn2.addEventListener("click", () => predictForRow(1));
  }
}

// ────────────────────────────────────────────
// 基准换算
// ────────────────────────────────────────────

function initConvertForm() {
  const form = $("#convert-form");
  if (!form) return;
  const errorBox = $("#convert-error");
  const resultCard = $("#convert-result");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    hide(errorBox);
    hide(resultCard);
    errorBox.textContent = "";

    const valueInput = $("#convert-value");
    const value = parseFloat(valueInput.value);
    if (Number.isNaN(value)) {
      valueInput.classList.add("input-invalid");
      errorBox.textContent = "请输入待换算的数值。";
      show(errorBox);
      return;
    }
    valueInput.classList.remove("input-invalid");

    const fromBasis = $("#from-basis").value;
    const toBasis = $("#to-basis").value;

    const mad = $("#mad").value.trim();
    const mt = $("#mt").value.trim();
    const ashAd = $("#ash-ad").value.trim();

    const payload = {
      value,
      from_basis: fromBasis,
      to_basis: toBasis,
      mad: mad === "" ? null : parseFloat(mad),
      mt: mt === "" ? null : parseFloat(mt),
      ash_ad: ashAd === "" ? null : parseFloat(ashAd),
    };

    try {
      const data = await apiPost("/convert", payload);
      setText("convert-original", data.original_value);
      setText("convert-from", data.from_basis);
      setText("convert-to", data.to_basis);
      const v = data.converted_value;
      setText("convert-value-result", v != null ? v.toFixed(4) : "无结果");
      show(resultCard);
    } catch (err) {
      errorBox.textContent = err.message || String(err);
      show(errorBox);
    }
  });
}

// ────────────────────────────────────────────
// 箱线图分析
// ────────────────────────────────────────────

function parseNumberList(input) {
  const parts = input
    .split(/[,，\s]+/)
    .map((s) => s.trim())
    .filter(Boolean);
  const nums = parts.map((p) => parseFloat(p)).filter((n) => !Number.isNaN(n));
  return nums;
}

function initBoxplotForm() {
  const form = $("#boxplot-form");
  if (!form) return;
  const errorBox = $("#boxplot-error");
  const resultCard = $("#boxplot-result");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    hide(errorBox);
    hide(resultCard);
    errorBox.textContent = "";

    const fieldNameInput = $("#boxplot-field-name");
    const dataInput = $("#boxplot-data");
    const nums = parseNumberList(dataInput.value);

    if (!nums.length) {
      dataInput.classList.add("input-invalid");
      errorBox.textContent = "请至少输入 4 个有效数字。";
      show(errorBox);
      return;
    }
    dataInput.classList.remove("input-invalid");

    const payload = {
      field_name: fieldNameInput.value.trim() || null,
      data: nums,
    };

    try {
      const data = await apiPost("/analyse/boxplot", payload);
      const name = data.field_name || "数据";
      setText("boxplot-summary", `${name} 的箱线图统计结果：`);

      const toVal = (v) =>
        v == null || v === "" ? "" : typeof v === "number" ? v.toFixed(4) : v;

      setText("bp-q1", toVal(data.q1));
      setText("bp-q3", toVal(data.q3));
      setText("bp-iqr", toVal(data.iqr));
      setText("bp-lower", toVal(data.lower_fence));
      setText("bp-upper", toVal(data.upper_fence));
      setText("bp-median", toVal(data.median));
      setText("bp-mean", toVal(data.mean));
      setText("bp-outliers", (data.outliers || []).join(", "));

      show(resultCard);
    } catch (err) {
      errorBox.textContent = err.message || String(err);
      show(errorBox);
    }
  });
}

// ────────────────────────────────────────────
// 初始化
// ────────────────────────────────────────────

document.addEventListener("DOMContentLoaded", () => {
  const apiDisplay = document.getElementById("api-base-display");
  if (apiDisplay) {
    apiDisplay.textContent = API_BASE;
  }

  initTabs();
  initBlendForm();
  initAshFusionForm();
  initConvertForm();
  initBoxplotForm();
});

