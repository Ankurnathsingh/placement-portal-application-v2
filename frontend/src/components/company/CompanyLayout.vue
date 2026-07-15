<template>

    <div>
        <nav class="navbar navbar-expand-lg navbar-dark bg-dark px-3">

            <RouterLink class="navbar-brand" to="/company/dashboard">
                {{ companyName }}
            </RouterLink>


            <div class="collapse navbar-collapse">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item">
                        <RouterLink class="nav-link" to="/company/dashboard"> Dashboard </RouterLink>
                    </li>

                    <li class="nav-item">
                        <RouterLink class="nav-link" to="/company/profile"> Profile </RouterLink>
                    </li>

                    <li class="nav-item">
                        <RouterLink class="nav-link" to="/company/drives"> Placement Drives </RouterLink>
                    </li>

                    <li class="nav-item">
                        <RouterLink class="nav-link" to="/company/applications"> Applications </RouterLink>
                    </li>

                </ul>

                <button class="btn btn-primary ms-2" @click="logout"> Logout </button>
            </div>
        </nav>


        <div class="container mt-4">
            <RouterView />
        </div>

    </div>
</template>


<script setup>

import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { getCompanyProfile } from "../../services/company";

const router = useRouter();
const companyName = ref("Company");

const loadCompany = async () => {
    try {
        const response = await getCompanyProfile();
        companyName.value = response.data.company.full_name;
    }

    catch (error) {
        console.log(error);
    }
};

const logout = () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("role");
    router.push("/");
};

onMounted(loadCompany);
</script>


<style scoped>

.nav-link.router-link-active {
    font-weight: 600;
    border-bottom: 3px solid #0d6efd;
}

</style>