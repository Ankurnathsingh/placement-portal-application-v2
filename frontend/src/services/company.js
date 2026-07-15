import api from "./api";


// COMPANY DASHBOARD
export const getCompanyDashboard = () => api.get("/company/dashboard");


// COMPANY PROFILE
export const getCompanyProfile = () => api.get("/company/profile");
export const updateCompanyProfile = (data) => api.patch("/company/profile", data);


// PLACEMENT DRIVES
export const getCompanyDrives = () => api.get("/company/drives");
export const createCompanyDrive = (data) => api.post("/company/drives", data);
export const getCompanyDrive = (id) => api.get(`/company/drives/${id}`); 
export const updateCompanyDrive = (id, data) => api.patch(`/company/drives/${id}`, data);
export const closeCompanyDrive = (id) => api.patch(`/company/drives/${id}/close`);
export const openCompanyDrive = (id) => api.patch(`/company/drives/${id}/open`); 
export const getDriveApplications = (id) => api.get(`/company/drives/${id}/applications`);


// APPLICATIONS
export const getCompanyApplications = () => api.get("/company/applications");
export const updateApplicationStatus = (id, data) => api.patch(`/company/applications/${id}/status`, data);
export const scheduleInterview = (id, data) => api.post(`/company/applications/${id}/interview`, data);


// STUDENTS
export const getApplicantStudent = (id) => api.get(`/company/students/${id}`);


export const exportCompanyApplications = () => {

    return api.post(
        "/company/export-applications"
    )

}


export const checkCsvResult = (taskId) => {

    return api.get(
        `/csv-result/${taskId}`
    )

}