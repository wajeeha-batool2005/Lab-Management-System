// scripts.js - Complete ready-to-paste JS for LMS frontend

document.addEventListener("DOMContentLoaded", () => {
    const baseUrl = "http://127.0.0.1:8000/";
    
    // -------------------------
    // LOGIN
    // -------------------------
    const loginForm = document.getElementById("loginForm");
    if (loginForm) {
        loginForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const username = document.getElementById("username").value;
            const password = document.getElementById("password").value;
            
            try {
                const res = await fetch(`${baseUrl}accounts/login/`, {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({username, password}),
                    credentials: "include"
                });
                const data = await res.json();
                if (res.ok) {
                    alert("Login successful");
                    window.location.href = "dashboard.html";
                } else {
                    alert(data.error);
                }
            } catch (err) {
                console.error(err);
                alert("Login failed");
            }
        });
    }

    // -------------------------
    // LOGOUT
    // -------------------------
    const logoutBtn = document.getElementById("logoutBtn");
    if (logoutBtn) {
        logoutBtn.addEventListener("click", async () => {
            try {
                await fetch(`${baseUrl}accounts/logout/`, {credentials: "include"});
            } catch (err) { console.error(err); }
            window.location.href = "login.html";
        });
    }

    // -------------------------
    // LABS CRUD
    // -------------------------
    async function fetchLabs() {
        try {
            const res = await fetch(`${baseUrl}labs/`, {credentials: "include"});
            const labs = await res.json();
            const table = document.getElementById("labsTableBody");
            if (table) {
                table.innerHTML = "";
                labs.forEach(lab => {
                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td>${lab.id}</td>
                        <td>${lab.name}</td>
                        <td>${lab.location}</td>
                        <td>${lab.owner__username}</td>
                        <td>${new Date(lab.created_at).toLocaleString()}</td>
                        <td>
                            <button onclick="editLab(${lab.id})">Edit</button>
                            <button onclick="deleteLab(${lab.id})">Delete</button>
                        </td>
                    `;
                    table.appendChild(tr);
                });
            }
        } catch (err) {
            console.error(err);
        }
    }

    async function createLab(e) {
        e.preventDefault();
        const name = document.getElementById("labName").value;
        const location = document.getElementById("labLocation").value;
        try {
            const res = await fetch(`${baseUrl}labs/create/`, {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({name, location, owner: window.username || "labadmin"}),
                credentials: "include"
            });
            const data = await res.json();
            if (res.ok) {
                alert("Lab created successfully");
                fetchLabs();
            } else {
                alert(data.error);
            }
        } catch (err) { console.error(err); }
    }

    async function deleteLab(id) {
        if (!confirm("Are you sure to delete this lab?")) return;
        try {
            const res = await fetch(`${baseUrl}labs/${id}/delete/`, {
                method: "DELETE",
                credentials: "include"
            });
            const data = await res.json();
            if (res.ok) {
                alert(data.message);
                fetchLabs();
            } else {
                alert(data.error);
            }
        } catch (err) { console.error(err); }
    }

    window.createLab = createLab;
    window.deleteLab = deleteLab;

    // -------------------------
    // STAFF CRUD
    // -------------------------
    async function fetchStaff() {
        try {
            const res = await fetch(`${baseUrl}staff/`, {credentials: "include"});
            const staffList = await res.json();
            const table = document.getElementById("staffTableBody");
            if (table) {
                table.innerHTML = "";
                staffList.forEach(staff => {
                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td>${staff.id}</td>
                        <td>${staff.full_name}</td>
                        <td>${staff.email}</td>
                        <td>${staff.phone || ""}</td>
                        <td>${staff.role}</td>
                        <td>${new Date(staff.created_at).toLocaleString()}</td>
                        <td>
                            <button onclick="editStaff(${staff.id})">Edit</button>
                            <button onclick="deleteStaff(${staff.id})">Delete</button>
                        </td>
                    `;
                    table.appendChild(tr);
                });
            }
        } catch (err) { console.error(err); }
    }

    async function createStaff(e) {
        e.preventDefault();
        const full_name = document.getElementById("staffName").value;
        const email = document.getElementById("staffEmail").value;
        const phone = document.getElementById("staffPhone").value;
        const role = document.getElementById("staffRole").value;
        const labs = Array.from(document.getElementById("staffLabs").selectedOptions).map(o => parseInt(o.value));

        try {
            const res = await fetch(`${baseUrl}staff/create/`, {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({full_name, email, phone, role, labs}),
                credentials: "include"
            });
            const data = await res.json();
            if (res.ok) {
                alert("Staff created successfully");
                fetchStaff();
            } else {
                alert(data.error);
            }
        } catch (err) { console.error(err); }
    }

    async function deleteStaff(id) {
        if (!confirm("Are you sure to delete this staff?")) return;
        try {
            const res = await fetch(`${baseUrl}staff/${id}/delete/`, {
                method: "DELETE",
                credentials: "include"
            });
            const data = await res.json();
            if (res.ok) {
                alert(data.message);
                fetchStaff();
            } else {
                alert(data.error);
            }
        } catch (err) { console.error(err); }
    }

    window.createStaff = createStaff;
    window.deleteStaff = deleteStaff;

    // -------------------------
    // RESOURCES CRUD
    // -------------------------
    // async function fetchResources() {
    window.fetchResources = async function() {
        try {
            const res = await fetch(`${baseUrl}resources/`, {credentials: "include"});
            const resources = await res.json();
            const table = document.getElementById("resourcesTableBody");
            if (table) {
                table.innerHTML = "";
                resources.forEach(r => {
                    const tr = document.createElement("tr");
                    tr.innerHTML = `
                        <td>${r.id}</td>
                        <td>${r.name}</td>
                        <td>${r.type}</td>
                        <td>${r.quantity}</td>
                        <td>${r.lab}</td>
                        <td>
                            <button onclick="editResource(${r.id})">Edit</button>
                            <button onclick="deleteResource(${r.id})">Delete</button>
                        </td>
                    `;
                    table.appendChild(tr);
                });
            }
        } catch (err) { console.error(err); }
    }

    async function createResource(e) {
        e.preventDefault();
        const name = document.getElementById("resourceName").value;
        const type = document.getElementById("resourceType").value;
        const quantity = parseInt(document.getElementById("resourceQuantity").value);
        const lab = parseInt(document.getElementById("resourceLab").value);

        try {
            const res = await fetch(`${baseUrl}resources/`, {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({name, resource_type: type, quantity, lab}),
                credentials: "include"
            });
            const data = await res.json();
            if (res.ok) {
                alert("Resource created successfully");
                fetchResources();
            } else {
                alert(data.error);
            }
        } catch (err) { console.error(err); }
    }

    async function deleteResource(id) {
        if (!confirm("Are you sure to delete this resource?")) return;
        try {
            const res = await fetch(`${baseUrl}resources/${id}/`, {
                method: "DELETE",
                credentials: "include"
            });
            const data = await res.json();
            if (res.ok) {
                alert(data.message);
                fetchResources();
            } else {
                alert(data.error);
            }
        } catch (err) { console.error(err); }
    }

    window.createResource = createResource;
    window.deleteResource = deleteResource;

    // -------------------------
    // INITIAL FETCHES
    // -------------------------
    if (document.getElementById("labsTableBody")) fetchLabs();
    if (document.getElementById("staffTableBody")) fetchStaff();
    if (document.getElementById("resourcesTableBody")) fetchResources();



    // -------------------------
// LAB SUMMARY POPUP
// -------------------------
const summaryBtn = document.getElementById("summaryBtn");
const popup = document.getElementById("summaryPopup");
const closeBtn = document.getElementById("closePopupBtn");
const summaryBody = document.getElementById("summaryBody");


});
