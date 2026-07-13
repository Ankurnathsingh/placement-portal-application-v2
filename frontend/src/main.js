
import { createApp } from "vue"

import "bootstrap/dist/css/bootstrap.min.css"
import "bootstrap/dist/js/bootstrap.bundle.min.js"

import App from "./App.vue"
import { router } from "./routes.js"


createApp(App).use(router).mount("#app")