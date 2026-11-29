(() => {
 const byId=id=>document.getElementById(id);
 window.PlateState=window.PlateState||{name:"Student",meals:[],total:null,cost:0};
 let toastTimer;
 window.PlateUI={toast(message){const el=byId("toast");el.textContent=message;el.classList.add("show");clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.classList.remove("show"),2600);}};
 const pageNames={home:"Overview",planner:"Meal planner",nutrition:"Nutrition",shopping:"Shopping list",recipes:"Recipe board"};
 function navigate(page){document.querySelectorAll(".page").forEach(p=>p.classList.toggle("active",p.id==="page-"+page));document.querySelectorAll(".nav-link").forEach(a=>a.classList.toggle("active",a.dataset.page===page));byId("pageCrumb").textContent=pageNames[page]||"Overview";document.querySelector(".sidebar").classList.remove("open");window.location.hash=page;window.scrollTo({top:0,behavior:"smooth"});if(page==="shopping")window.PlateShopping.render();if(page==="nutrition")window.PlateNutrition.draw();}
 document.querySelectorAll(".nav-link").forEach(a=>a.addEventListener("click",e=>{e.preventDefault();navigate(a.dataset.page);}));
 document.querySelectorAll("[data-goto]").forEach(b=>b.addEventListener("click",()=>navigate(b.dataset.goto)));
 byId("menuToggle").addEventListener("click",()=>document.querySelector(".sidebar").classList.toggle("open"));
 byId("profileShortcut").addEventListener("click",()=>navigate("planner"));
 byId("todayLabel").textContent=new Intl.DateTimeFormat("en-IN",{weekday:"short",day:"numeric",month:"short"}).format(new Date());
 byId("dailyBudget").value=120;byId("budgetValue").textContent="₹120";
 function recipeCard(r){return `<article class="recipe-card"><div class="recipe-visual">${r.emoji}<span class="cost-tag">₹${r.cost} / serve</span></div><div class="recipe-info"><h3>${escapeHtml(r.name)}</h3><p>${escapeHtml(r.description||"A student-friendly budget recipe.")}</p><div class="recipe-tags"><span>${r.type}</span><span>${r.kcal} kcal</span><span>${r.protein}g protein</span></div><button data-recipe="${r.id}">View recipe ↗</button></div></article>`;}
 function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
 function renderRecipes(){const q=byId("recipeSearch").value.toLowerCase(),f=byId("recipeFilter").value;const recipes=window.PlateData.recipes.filter(r=>(f==="all"||r.type===f)&&(`${r.name} ${r.ingredients.join(" ")}`).toLowerCase().includes(q));byId("recipeGrid").innerHTML=recipes.length?recipes.map(recipeCard).join(""):'<div class="panel">No recipes match your search. Try another ingredient or filter.</div>';}
 byId("recipeSearch").addEventListener("input",renderRecipes);byId("recipeFilter").addEventListener("change",renderRecipes);
 function openRecipe(id){const r=window.PlateData.recipes.find(x=>x.id===id)||window.PlateState.customRecipes?.find(x=>x.id===id);if(!r)return;byId("modalTitle").textContent=r.name;byId("modalBody").innerHTML=`<div class="modal-content"><p>${escapeHtml(r.description||"A community-shared recipe.")} · ₹${r.cost} estimated · ${r.kcal||"—"} kcal</p><h4>Ingredients</h4><ul>${r.ingredients.map(x=>`<li>${escapeHtml(x)}</li>`).join("")}</ul><h4>Instructions</h4><p>${escapeHtml(r.instructions||"Follow your usual preparation method.")}</p></div>`;byId("recipeModal").classList.add("open");}
 byId("recipeGrid").addEventListener("click",e=>{const b=e.target.closest("[data-recipe]");if(b)openRecipe(b.dataset.recipe);});
 function openShare(){byId("shareModal").classList.add("open");}
 byId("addRecipeBtn").addEventListener("click",openShare);byId("addRecipeLink").addEventListener("click",openShare);
 document.querySelectorAll("[data-close-modal]").forEach(b=>b.addEventListener("click",()=>b.closest(".modal-backdrop").classList.remove("open")));
 document.querySelectorAll(".modal-backdrop").forEach(m=>m.addEventListener("click",e=>{if(e.target===m)m.classList.remove("open");}));
 byId("shareForm").addEventListener("submit",e=>{e.preventDefault();const r={id:"custom-"+Date.now(),name:byId("shareName").value.trim(),type:byId("shareDiet").value,cost:Number(byId("shareCost").value),kcal:0,protein:0,emoji:"🍲",description:"Shared by a student in the PlatePilot community.",ingredients:byId("shareIngredients").value.split(",").map(x=>x.trim()).filter(Boolean),instructions:byId("shareInstructions").value.trim()};window.PlateState.customRecipes??=[];window.PlateState.customRecipes.unshift(r);window.PlateData.recipes.unshift(r);renderRecipes();byId("shareForm").reset();byId("shareModal").classList.remove("open");window.PlateUI.toast("Recipe shared on this device.");});
 document.querySelector(".close-note").addEventListener("click",()=>document.querySelector(".bottom-note").remove());
 window.addEventListener("hashchange",()=>{const p=location.hash.slice(1);if(pageNames[p])navigate(p);});
 // Local browser persistence for profile and budget.
 try{const saved=JSON.parse(localStorage.getItem("platepilot-profile")||"{}");if(saved.name){byId("studentName").value=saved.name;window.PlateState.name=saved.name;byId("sidebarName").textContent=saved.name;}if(saved.budget){byId("dailyBudget").value=saved.budget;byId("budgetValue").textContent="₹"+saved.budget;}byId("preferencesForm").addEventListener("submit",()=>localStorage.setItem("platepilot-profile",JSON.stringify({name:byId("studentName").value,budget:byId("dailyBudget").value})));}catch(e){}
 window.PlatePlanner.generate();renderRecipes();
 const start=location.hash.slice(1);if(pageNames[start])navigate(start);
})();