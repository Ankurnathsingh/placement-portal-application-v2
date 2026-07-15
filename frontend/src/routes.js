import {createRouter , createWebHistory } from "vue-router"

import HomePage from "./components/HomePage.vue"
import SigninPage from "./components/SigninPage.vue"
import SignupPage from "./components/SignupPage.vue"

import AdminLayout from "./components/admin/AdminLayout.vue"
import Dashboard from "./components/admin/Dashboard.vue"
import Students from "./components/admin/Students.vue"
import Companies from "./components/admin/Companies.vue"
import Drives from "./components/admin/Drives.vue"
import Applications from "./components/admin/Applications.vue"
import Search from "./components/admin/Search.vue"
import StudentDetail from "./components/admin/StudentDetail.vue"
import CompanyDetail from "./components/admin/CompanyDetail.vue"
import DriveDetail from "./components/admin/DriveDetail.vue"

import CompanyLayout from "./components/company/CompanyLayout.vue"
import CompanyDashboard from "./components/company/Dashboard.vue"
import CompanyProfile from "./components/company/Profile.vue"
import CompanyProfileEdit from "./components/company/ProfileEdit.vue"
import CompanyDrives from "./components/company/Drives.vue"
import CompanyDriveCreate from "./components/company/DriveCreate.vue"
import CompanyDriveDetail from "./components/company/DriveDetail.vue"
import CompanyDriveEdit from "./components/company/DriveEdit.vue"
import CompanyApplications from "./components/company/Applications.vue"
import DriveApplications from "./components/company/DriveApplications.vue"
import CompanyStudentDetail from "./components/company/StudentDetail.vue"


const routes = [

    {path: "/",component: HomePage },

    {path: "/signin/:role",component: SigninPage},

    {path: "/signup/:role",component: SignupPage},

    {path:"/admin",component:AdminLayout,
        children:[
        {path:"dashboard",component:Dashboard},
        {path:"students",component:Students},
        {path:"companies",component:Companies},
        {path:"drives",component:Drives},
        {path:"applications",component:Applications},
        {path:"search",component:Search},
        {path:"student/:id",component:StudentDetail},
        {path:"company/:id",component:CompanyDetail},
        {path:"drive/:id",component:DriveDetail}
        ]
    },

     {path: "/company", component: CompanyLayout, 
        children: [
            {path: "dashboard",component: CompanyDashboard},
            {path: "profile",component: CompanyProfile},
            {path: "profile/edit",component: CompanyProfileEdit},
            {path: "drives",component: CompanyDrives},
            {path: "drives/create",component: CompanyDriveCreate},
            {path: "drives/:id",component: CompanyDriveDetail},
            {path: "drives/:id/edit",component: CompanyDriveEdit},
            {path: "drives/:id/applications",component: DriveApplications},
            {path: "applications",component: CompanyApplications},
            {path: "student/:id",component: CompanyStudentDetail}
        ]
    }
]


export const router = createRouter({
    history: createWebHistory(),
    routes
})

// from represents the current route (from.path) 
router.beforeEach((to, from, next) => { // global navigation guard, runs before every navigation

    const token = localStorage.getItem("access_token");
    const role = localStorage.getItem("role");

    if (to.path.startsWith("/admin")) { // to -> Represents the route the user is trying to visit and to.path -> is the path in the url

        if (!token || role != "admin") {
            return next("/signin/admin");
        }
    }

     if (to.path.startsWith("/company")) {
        if (!token || role != "company") {
            return next("/signin/company");
        }
    }

    next(); // Allow navigation:

});