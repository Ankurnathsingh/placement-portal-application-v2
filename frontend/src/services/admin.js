import api from "./api";


// ADMIN DASHBOARD
export const getAdminDashboard = () => api.get("/admin/dashboard"); // implicit returns

// STUDENTS
export const getStudents = () => api.get("/admin/students");
export const getStudent = (id) => api.get(`/admin/students/${id}`);
export const blacklistStudent = (id) => api.patch(`/admin/students/${id}/blacklist`);
export const unblacklistStudent = (id) => api.patch(`/admin/students/${id}/unblacklist`);


// COMPANIES
export const getCompanies = () => api.get("/admin/companies");
export const getCompany = (id) => api.get(`/admin/companies/${id}`);
export const approveCompany = (id) => api.patch(`/admin/companies/${id}/approve`);
export const rejectCompany = (id) => api.patch(`/admin/companies/${id}/reject`);
export const blacklistCompany = (id) => api.patch(`/admin/companies/${id}/blacklist`);
export const unblacklistCompany = (id) => api.patch(`/admin/companies/${id}/unblacklist`);


// PLACEMENT DRIVES
export const getDrives = () => api.get("/admin/drives");
export const getDrive = (id) => api.get(`/admin/drives/${id}`);
export const approveDrive = (id) => api.patch(`/admin/drives/${id}/approve`);
export const rejectDrive = (id) => api.patch(`/admin/drives/${id}/reject`);
export const blockDrive = (id) => api.patch(`/admin/drives/${id}/block`);
export const unblockDrive = (id) => api.patch(`/admin/drives/${id}/unblock`);


// APPLICATIONS
export const getApplications = () => api.get("/admin/applications");
export const blockApplication = (id) => api.patch(`/admin/applications/${id}/block`);
export const unblockApplication = (id) => api.patch(`/admin/applications/${id}/unblock`);


// SEARCH
export const searchAdmin = (type, query) =>
    api.get("/admin/search", {
        params: {
            type,
            query
        }
    });