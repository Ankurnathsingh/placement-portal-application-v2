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


const routes = [

    {path: "/",component: HomePage },

    {path: "/signin/:role",component: SigninPage},

    {path: "/signup/:role",component: SignupPage},

    {path:"/admin",component:AdminLayout,children:[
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

    next(); // Allow navigation:

});