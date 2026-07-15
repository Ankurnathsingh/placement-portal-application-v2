<template>
    <div>
        <h3>Company Profile</h3>

        <!-- MESSAGE -->
        <div v-if="message" class="alert alert-danger mt-3">
            {{ message }}
        </div>

        <!-- LOADING -->
        <div v-if="loading" class="text-center mt-5">
            <div class="spinner-border text-primary"></div>
        </div>

        <!-- COMPANY -->
        <div v-else-if="company" class="card shadow" style="max-width: 600px;">
            <div class="card-header bg-primary text-white">
                <h5 class="mb-0">{{ company.full_name }}</h5>
            </div>

            <div class="card-body">
                <p>
                    <strong>ID:</strong>
                    {{ company.id }}
                </p>

                <p>
                    <strong>Email:</strong>
                    {{ company.email }}
                </p>

                <p>
                    <strong>Description:</strong>
                    {{ company.description }}
                </p>

                <p>
                    <strong>Address:</strong>
                    {{ company.address }}
                </p>

                <p>
                    <strong>Active Placement Drives:</strong>
                    {{ company.total_active_drives }}
                </p>

                <p>
                    <strong>Website:</strong>
                    <a :href="company.website" target="_blank" rel="noopener noreferrer" class="btn btn-sm btn-outline-primary ms-1">
                        Visit Website
                    </a>
                </p>

                <br>

                <div class="d-flex justify-content-center">
                    <router-link to="/student/drives" class="btn btn-primary">
                        View Placement Drives
                    </router-link>
                </div>
            </div>
        </div>

        <!-- FAILED -->
        <div v-else-if="!loading" class="card text-center mt-4">
            <div class="card-body">
                <h5 class="card-title">Company Unavailable</h5>
                <p class="card-text">This company is currently unavailable.</p>

                <router-link to="/student/drives" class="btn btn-primary">
                    Back to Placement Drives
                </router-link>
            </div>
        </div>
    </div>
</template>

<script>
import { getStudentCompany } from "../../services/student";

export default {
    data() {
        return {
            company: null,
            loading: true,
            message: ""
        };
    },

    async mounted() {
        await this.loadCompany();
    },

    methods: {
        async loadCompany() {
            try {
                const response = await getStudentCompany(this.$route.params.id);
                this.company = response.data.company;
            } catch (error) {
                this.message = error.response?.data?.message || "Failed to load company details";
            } finally {
                this.loading = false;
            }
        }
    }
};
</script>