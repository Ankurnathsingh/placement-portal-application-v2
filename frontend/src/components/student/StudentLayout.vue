<template>
    <div>
        <!-- NAVBAR -->
        <nav class="navbar navbar-expand-lg navbar-dark bg-dark px-3">
            <router-link class="navbar-brand" to="/student/dashboard">
                {{ studentName }}
            </router-link>

            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#studentNavbar">
                <span class="navbar-toggler-icon"></span>
            </button>

            <div id="studentNavbar" class="collapse navbar-collapse">
                <!-- NAVIGATION -->
                <ul class="navbar-nav me-auto">
                    <li class="nav-item">
                        <router-link class="nav-link" active-class="active" to="/student/dashboard">
                            Dashboard
                        </router-link>
                    </li>

                    <li class="nav-item">
                        <router-link class="nav-link" active-class="active" to="/student/profile">
                            Profile
                        </router-link>
                    </li>

                    <li class="nav-item">
                        <router-link class="nav-link" active-class="active" to="/student/drives">
                            Placement Drives
                        </router-link>
                    </li>

                    <li class="nav-item">
                        <router-link class="nav-link" active-class="active" to="/student/applications">
                            Applications
                        </router-link>
                    </li>

                    <li class="nav-item">
                        <router-link class="nav-link" active-class="active" to="/student/interviews">
                            Interviews
                        </router-link>
                    </li>
                </ul>

                <!-- SEARCH -->
                <form class="d-flex" @submit.prevent="search">
                    <input v-model="searchQuery" class="form-control me-2" type="text" placeholder="Search..." required>

                    <select v-model="searchType" class="form-select me-2">
                        <option value="company">Company</option>
                        <option value="position">Position</option>
                        <option value="skills">Skills</option>
                    </select>

                    <button class="btn btn-outline-light" type="submit">Search</button>
                </form>

                <!-- LOGOUT -->
                <button class="btn btn-primary ms-2" @click="logout">Logout</button>
            </div>
        </nav>

        <!-- PAGE CONTENT -->
        <div class="container mt-4">
            <router-view />
        </div>
    </div>
</template>

<script>
import { getStudentDashboard } from "../../services/student";

export default {
    data() {
        return {
            studentName: "Student",
            searchQuery: "",
            searchType: "company"
        };
    },

    async mounted() {
        try {
            const response = await getStudentDashboard();
            this.studentName = response.data.student_name;
        } catch (error) {
            console.error("Failed to load student information", error);
        }
    },

    methods: {
        search() {
            const query = this.searchQuery.trim();

            if (!query) {
                return;
            }

            this.$router.push({
                path: "/student/drives",
                query: {
                    [this.searchType]: query
                }
            });

            this.searchQuery = "";
        },

        logout() {
            localStorage.removeItem("access_token");
            localStorage.removeItem("role");
            this.$router.push("/");
        }
    }
};
</script>

<style scoped>
.nav-link.active {
    font-weight: 600;
    border-bottom: 3px solid #0d6efd;
}
</style>