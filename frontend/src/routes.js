import {createRouter , createWebHistory } from "vue-router"
import HomePage from "./components/HomePage.vue"
import SigninPage from "./components/SigninPage.vue"
import SignupPage from "./components/SignupPage.vue"


const routes = [

    {path: "/",component: HomePage },

    {path: "/signin/:role",component: SigninPage},

    {path: "/signup/:role",component: SignupPage}
]


export const router = createRouter({
    history: createWebHistory(),
    routes
})