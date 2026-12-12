(function () {
  "use strict";
  var root = document.getElementById("bef-fastds");
  if (!root) return;
  var WA_NUMBER = "919351466977";
  var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  window.dataLayer = window.dataLayer || [];
  function track(event, params) {
    var p = { event: event, service: "fast-ds-2026" };
    for (var k in params || {}) p[k] = params[k];
    window.dataLayer.push(p);
  }
  root.addEventListener("click", function (e) {
    var t = e.target.closest("[data-fd-track]");
    if (t) track("cta_click", { location: t.getAttribute("data-fd-track") });
  });

  /* ---- Countdown to 31 December 2026, 23:59:59 IST ---- */
  var DEADLINE = Date.UTC(2026, 11, 31, 18, 29, 59); // 23:59:59 IST = 18:29:59 UTC
  var cd = root.querySelector("[data-fd-countdown]");
  function pad(n) {
    return String(n).padStart(2, "0");
  }
  function tick() {
    if (!cd) return;
    var ms = Math.max(0, DEADLINE - Date.now());
    var parts = [Math.floor(ms / 86400000), Math.floor(ms / 3600000) % 24, Math.floor(ms / 60000) % 60, Math.floor(ms / 1000) % 60];
    var b = cd.querySelectorAll("b");
    parts.forEach(function (v, i) {
      var s = pad(v);
      if (b[i] && b[i].textContent !== s) b[i].textContent = s;
    });
    cd.setAttribute("aria-label", parts[0] + " days " + parts[1] + " hours left to file FAST-DS Form 1");
  }
  tick();
  setInterval(tick, 1000);

  /* ---- Reveal on scroll and count-up numbers ---- */
  var reveals = root.querySelectorAll(".fd-reveal");
  var counters = root.querySelectorAll("[data-fd-count]");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (en) {
          if (!en.isIntersecting) return;
          en.target.classList.add("is-in");
          io.unobserve(en.target);
        });
      },
      { rootMargin: "0px 0px -8% 0px" },
    );
    reveals.forEach(function (el) {
      io.observe(el);
    });
    if (!calm) {
      var cio = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (!en.isIntersecting) return;
          cio.unobserve(en.target);
          var el = en.target,
            to = Number(el.getAttribute("data-fd-count")),
            t0 = null;
          var step = function (t) {
            if (t0 === null) t0 = t;
            var k = Math.min(1, (t - t0) / 1200);
            el.textContent = String(Math.round(to * (1 - Math.pow(1 - k, 3))));
            if (k < 1) requestAnimationFrame(step);
          };
          requestAnimationFrame(step);
        });
      });
      counters.forEach(function (el) {
        cio.observe(el);
      });
    }
  } else {
    reveals.forEach(function (el) {
      el.classList.add("is-in");
    });
  }

  /* ---- WhatsApp chat demo: replay every 14 seconds ---- */
  var chat = root.querySelector("[data-fd-chat]");
  if (chat && !calm) {
    setInterval(function () {
      var fresh = chat.cloneNode(true);
      chat.parentNode.replaceChild(fresh, chat);
      chat = fresh;
    }, 14000);
  }

  /* ---- Money formatting (input in ₹ lakh) ---- */
  function money(lakh) {
    if (lakh >= 100) return "₹" + (Math.round(lakh) / 100).toLocaleString("en-IN", { maximumFractionDigits: 2 }) + " crore";
    return "₹" + (Math.round(lakh * 100) / 100).toLocaleString("en-IN", { maximumFractionDigits: 2 }) + " lakh";
  }
  function rupees(n) {
    return "₹" + Math.round(n).toLocaleString("en-IN");
  }
  function row(label, value, cls) {
    return "<div" + (cls ? ' class="' + cls + '"' : "") + "><dt>" + label + "</dt><dd>" + value + "</dd></div>";
  }

  /* ---- Calculator (section 133 Table; BMA comparison from official FAQ Q66) ---- */
  var cA = root.querySelector("#fd-c-a"),
    cB = root.querySelector("#fd-c-b"),
    cN = root.querySelector("#fd-c-n");
  var used = false;
  function fee(totalLakh) {
    if (totalLakh <= 20) return 25000;
    if (totalLakh <= 100) return 35000;
    if (totalLakh <= 300) return 50000;
    if (totalLakh <= 500) return 60000;
    return 0;
  }
  function calc() {
    if (!cA) return;
    var A = Math.max(0, Number(cA.value) || 0),
      B = Math.max(0, Number(cB.value) || 0),
      N = Math.max(0, Math.round(Number(cN.value) || 0));
    var okA = A <= 100,
      okB = B <= 500;
    var payA = A > 0 && okA ? A * 0.6 : 0;
    var payB = B > 0 && okB ? 1 : 0;
    var bmaA = A * 1.2,
      bmaB = B > 0 ? 10 * Math.max(N, 1) : 0;
    var verdict;
    if (A === 0 && B === 0) verdict = "Enter your values to see the estimate.";
    else if (!okA && !okB) verdict = "Both totals are above the limits, so FAST-DS is not available. Talk to us about other options.";
    else if (!okA) verdict = "Category A is above ₹1 crore, so it can’t be declared. Category B is fine.";
    else if (!okB) verdict = "Category B is above ₹5 crore, so it can’t be declared. Category A is fine.";
    else if (A > 0 && B > 0) verdict = "Eligible for both categories, in one Form 1.";
    else if (B > 0) verdict = "Eligible for Category B: one flat ₹1 lakh fee.";
    else verdict = "Eligible for Category A: 60% of the value.";
    root.querySelector("#fd-c-verdict").textContent = verdict;
    var total = payA + payB,
      bma = (okA ? bmaA : 0) + (okB ? bmaB : 0),
      save = Math.max(0, bma - total);
    var f = fee(A + B);
    root.querySelector("#fd-c-out").innerHTML = [
      row("Category A (60%)", A > 0 ? (okA ? money(payA) : "Not eligible") : "—"),
      row("Category B (flat fee)", B > 0 ? (okB ? money(payB) : "Not eligible") : "—"),
      row("Total under FAST-DS", money(total)),
      row("Under the Black Money Act", money(bma)),
      row("You could save", money(save), "fd-save"),
      row("Our fee", f ? rupees(f) + " + GST" : "Custom quote", "fd-fee"),
    ].join("");
  }
  if (cA) {
    [cA, cB, cN].forEach(function (el) {
      el.addEventListener("input", function () {
        if (!used) {
          used = true;
          track("calculator_use", { tool: "fast_ds_cost" });
        }
        calc();
      });
    });
    calc();
  }

  /* ---- Pricing buttons pre-select the value range in the form ---- */
  var valueSel = root.querySelector("#fd-value");
  root.querySelectorAll("[data-fd-plan]").forEach(function (a) {
    a.addEventListener("click", function () {
      if (valueSel) valueSel.value = a.getAttribute("data-fd-plan");
      track("select_plan", { plan: a.getAttribute("data-fd-plan") });
    });
  });

  /* ---- Consultation form → WhatsApp message (nothing is emailed or stored) ---- */
  var form = root.querySelector("#fd-form");
  var modal = root.querySelector("#fd-preview");
  var preview = root.querySelector("#fd-preview-text");
  var confirmBtn = root.querySelector("#fd-confirm");
  function setErr(id, msg, input) {
    var el = root.querySelector("#" + id);
    if (el) el.textContent = msg || "";
    if (input) input.setAttribute("aria-invalid", msg ? "true" : "false");
  }
  if (form) {
    var started = false;
    form.addEventListener("input", function () {
      if (!started) {
        started = true;
        track("form_start", { form_id: "fd-form" });
      }
    });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var f = form.elements;
      var name = f.name.value.trim(),
        phone = f.phone.value.replace(/[^\d+]/g, ""),
        bad = null;
      var holds = Array.prototype.slice
        .call(form.querySelectorAll("input[name='hold[]']:checked"))
        .map(function (c) {
          return c.value;
        });
      var nameOk = name.length >= 2;
      var phoneOk = /^\+?\d{10,15}$/.test(phone);
      setErr("fd-name-err", nameOk ? "" : "Please enter your name.", f.name);
      setErr("fd-phone-err", phoneOk ? "" : "Please enter a valid mobile number.", f.phone);
      setErr("fd-company-err", f.company.value ? "" : "Please select your company.", f.company);
      setErr("fd-status-err", f.status.value ? "" : "Please select how you filed your ITR.", f.status);
      setErr("fd-value-err", f.value.value ? "" : "Please select a value range.", f.value);
      setErr("fd-hold-err", holds.length ? "" : "Please pick at least one.", null);
      if (!nameOk) bad = f.name;
      else if (!phoneOk) bad = f.phone;
      else if (!f.company.value) bad = f.company;
      else if (!holds.length) bad = form.querySelector("input[name='hold[]']");
      else if (!f.status.value) bad = f.status;
      else if (!f.value.value) bad = f.value;
      if (bad) {
        bad.focus();
        return;
      }
      var lines = [
        "Hi Bharat e-Filing, I want a free FAST-DS 2026 eligibility check.",
        "",
        "Name: " + name,
        "Mobile: " + phone,
        "Company: " + f.company.value,
        "Broker: " + (f.broker.value || "Not selected"),
        "Holdings: " + holds.join(", "),
        "ITR status: " + f.status.value,
        "Value on 31 Mar 2026: " + f.value.value,
        "Perquisite taxed in Form 16: " + (f.taxed.value || "Not selected"),
        "Missing from Schedule FA: " + (f.years.value || "Not selected"),
      ];
      if (f.note.value.trim()) lines.push("Note: " + f.note.value.trim());
      lines.push("", "(Sent from the FAST-DS 2026 page, bharatefiling.com)");
      var msg = lines.join("\n");
      var url = "https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(msg);
      track("form_submit", { form_id: "fd-form", value_range: f.value.value });
      if (modal && typeof modal.showModal === "function") {
        preview.textContent = msg;
        confirmBtn.href = url;
        modal.showModal();
      } else {
        window.open(url, "_blank", "noopener");
      }
    });
  }
  if (modal) {
    root.querySelector("[data-fd-close]").addEventListener("click", function () {
      modal.close();
    });
    modal.addEventListener("click", function (e) {
      if (e.target === modal) modal.close();
    });
    confirmBtn.addEventListener("click", function () {
      track("generate_lead", { form_id: "fd-form", channel: "whatsapp" });
      setTimeout(function () {
        modal.close();
      }, 300);
    });
  }

  /* ---- Email documents: opens the visitor's email app with a drafted message ---- */
  var mailBtn = root.querySelector("#fd-mail-btn");
  if (mailBtn) {
    var subject = "FAST-DS 2026 – free eligibility check";
    var body = [
      "Hello Bharat e-Filing team,",
      "",
      "I would like a free eligibility check under the Foreign Assets of Small Taxpayers – Disclosure Scheme, 2026 (FAST-DS).",
      "",
      "My details:",
      "Name:",
      "Mobile / WhatsApp:",
      "City:",
      "Company:",
      "Broker / stock plan platform:",
      "Holdings (RSUs / ESOPs / ESPP / foreign bank account / other):",
      "Residential status and ITRs filed:",
      "Approximate value on 31 March 2026:",
      "Was the RSU / ESOP perquisite taxed in Form 16? (Yes / No):",
      "",
      "I have attached:",
      "- Broker statements and transaction history",
      "- Form 16 for the years of vesting",
      "- ITRs filed",
      "",
      "Please let me know whether I am eligible, the category, and the amount payable.",
      "",
      "Thank you,",
    ].join("\n");
    mailBtn.href = "mailto:info@bharatefiling.com?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
  }

  /* ---- Broker tabs (keyboard: arrow keys) ---- */
  var tabs = Array.prototype.slice.call(root.querySelectorAll(".fd-tabs [role='tab']"));
  function selectTab(tab) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      root.querySelector("#" + t.getAttribute("aria-controls")).hidden = !on;
    });
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () {
      selectTab(t);
    });
    t.addEventListener("keydown", function (e) {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      e.preventDefault();
      var next = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
      selectTab(next);
      next.focus();
    });
  });

  /* ---- Floating WhatsApp card: minimise to the round button for the visit ---- */
  var wa = root.querySelector("[data-fd-wa]");
  if (wa) {
    try {
      if (sessionStorage.getItem("fd_wa_min") === "1") wa.classList.add("is-min");
    } catch (err) {
      /* storage blocked: card stays open */
    }
    var x = wa.querySelector("[data-fd-wa-min]");
    if (x)
      x.addEventListener("click", function () {
        wa.classList.add("is-min");
        try {
          sessionStorage.setItem("fd_wa_min", "1");
        } catch (err) {
          /* ignore */
        }
      });
  }
})();
