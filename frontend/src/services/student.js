import api from "./api";


// STUDENT DASHBOARD
export const getStudentDashboard = () => api.get("/student/dashboard");


// STUDENT PROFILE
export const getStudentProfile = () =>        api.get("/student/profile");
export const updateStudentProfile = (data) => api.patch("/student/profile", data);


// PLACEMENT DRIVES
export const getStudentDrives = (params = {}) => api.get("/student/drives", { params });
export const getStudentDrive = (id) => api.get(`/student/drives/${id}`);
export const applyToDrive = (id) => api.post(`/student/drives/${id}/apply`);


// APPLICATIONS
export const getStudentApplications = () => api.get("/student/applications");
export const withdrawApplication = (id) =>  api.delete(`/student/applications/${id}/withdraw`);


// INTERVIEWS
export const getStudentInterviews = () => api.get("/student/interviews");


// COMPANIES
export const getStudentCompany = (id) => api.get(`/student/companies/${id}`);


export const exportStudentApplications = () => {

    return api.post(
        "/student/export-applications"
    )

}


export const checkCsvResult = (taskId) => {

    return api.get(
        `/csv-result/${taskId}`
    )

}