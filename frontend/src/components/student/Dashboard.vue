<template>
    <div>
        <h3 class="mb-4 text-center">Student Dashboard</h3>

        <div v-if="loading" class="text-center mt-5">
            <div class="spinner-border text-primary"></div>
        </div>

        <div v-else>
            <div class="row g-4">
                <!-- TOTAL DRIVES -->
                <div class="col-md-3">
                    <div class="card shadow p-3 h-100 text-center">
                        <h6 class="mb-2">Available Placement Drives</h6>
                        <h2 class="mb-3">{{ dashboard.total_drives }}</h2>

                        <router-link to="/student/drives" class="btn btn-sm btn-outline-primary">
                            View All
                        </router-link>
                    </div>
                </div>

                <!-- APPLICATIONS -->
                <div class="col-md-3">
                    <div class="card shadow p-3 h-100 text-center">
                        <h6 class="mb-2">My Applications</h6>
                        <h2 class="mb-3">{{ dashboard.total_applications }}</h2>

                        <router-link to="/student/applications" class="btn btn-sm btn-outline-primary">
                            View All
                        </router-link>
                    </div>
                </div>

                <!-- SHORTLISTED -->
                <div class="col-md-3">
                    <div class="card shadow p-3 h-100 text-center">
                        <h6 class="mb-2">Shortlisted</h6>
                        <h2 class="mb-3">{{ dashboard.total_shortlisted }}</h2>

                        <router-link to="/student/interviews" class="btn btn-sm btn-outline-primary">
                            View Interviews
                        </router-link>
                    </div>
                </div>

                <!-- SELECTED -->
                <div class="col-md-3">
                    <div class="card shadow p-3 h-100 text-center">
                        <h6 class="mb-2">Selected</h6>
                        <h2 class="mb-3">{{ dashboard.total_selected }}</h2>

                        <router-link to="/student/applications" class="btn btn-sm btn-outline-primary">
                            Check Applications
                        </router-link>
                    </div>
                </div>
            </div>

            <!-- NOTIFICATIONS -->
            <div class="card shadow mt-4">
                <div class="card-header">
                    <h5 class="mb-0">Notifications</h5>
                </div>

                <div class="card-body">
                    <div v-if="dashboard.notifications.length">
                        <div v-for="notification in dashboard.notifications" :key="notification.application_id" class="mb-2">
                            <div class="p-2 rounded" :class="notificationClass(notification.status)">
                                {{ notification.message }}
                            </div>
                        </div>
                    </div>

                    <p v-else class="text-muted mb-0">No new notifications</p>

                    <router-link to="/student/applications" class="btn btn-sm btn-outline-primary mt-3">
                        Check Applications
                    </router-link>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
import { getStudentDashboard } from "../../services/student";

export default {
    data() {
        return {
            loading: true,
            dashboard: {
                total_drives: 0,
                total_applications: 0,
                total_shortlisted: 0,
                total_selected: 0,
                notifications: []
            }
        };
    },

    async mounted() {
        await this.loadDashboard();
    },

    methods: {
        async loadDashboard() {
            try {
                const response = await getStudentDashboard();
                this.dashboard = response.data;
            } catch (error) {
                console.error("Failed to load student dashboard", error);
            } finally {
                this.loading = false;
            }
        },

        notificationClass(status) {
            if (status === "selected") {
                return "bg-success text-white";
            }

            if (status === "rejected") {
                return "bg-danger text-white";
            }

            if (status === "shortlisted") {
                return "bg-warning text-dark";
            }

            if (status === "blocked") {
                return "bg-secondary text-white";
            }

            return "bg-light";
        }
    }
};
</script>