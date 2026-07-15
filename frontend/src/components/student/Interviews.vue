<template>
    <div>
        <h3>Interview Schedules</h3>

        <!-- MESSAGE -->
        <div v-if="message" class="alert alert-danger mt-3">
            {{ message }}
        </div>

        <!-- LOADING -->
        <div v-if="loading" class="text-center mt-5">
            <div class="spinner-border text-primary"></div>
        </div>

        <!-- INTERVIEWS -->
        <div v-else-if="interviews.length" class="card shadow mt-3">
            <div class="card-header">
                <div class="row fw-bold">
                    <div class="col-2">Company</div>
                    <div class="col-2">Position</div>
                    <div class="col-2">Interview Date</div>
                    <div class="col-3">Interview Details</div>
                    <div class="col-1">Status</div>
                    <div class="col-2">Feedback</div>
                </div>
            </div>

            <div class="card-body">
                <div v-for="interview in interviews" :key="interview.application_id" class="row py-3 border-bottom align-items-center">
                    <!-- COMPANY -->
                    <div class="col-2">{{ interview.company_name }}</div>

                    <!-- DRIVE -->
                    <div class="col-2">
                        <router-link :to="`/student/drives/${interview.drive_id}`" class="text-decoration-none">
                            {{ interview.drive_title }}
                        </router-link>
                    </div>

                    <!-- DATE -->
                    <div class="col-2">{{ formatDateTime(interview.interview_date) }}</div>

                    <!-- DETAILS -->
                    <div class="col-3">{{ interview.interview_details }}</div>

                    <!-- STATUS -->
                    <div class="col-1">
                        <span class="badge" :class="statusClass(interview.status)">
                            {{ capitalize(interview.status) }}
                        </span>
                    </div>

                    <!-- FEEDBACK -->
                    <div class="col-2">
                        <span v-if="interview.feedback">{{ interview.feedback }}</span>
                        <span v-else class="text-muted">No feedback yet</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- EMPTY -->
        <div v-else class="card text-center mt-4">
            <div class="card-body">
                <h5 class="card-title">No Interviews Scheduled</h5>
                <p class="card-text">You currently have no scheduled interviews.</p>

                <router-link to="/student/applications" class="btn btn-primary">
                    View Applications
                </router-link>
            </div>
        </div>
    </div>
</template>

<script>
import { getStudentInterviews } from "../../services/student";

export default {
    data() {
        return {
            interviews: [],
            loading: true,
            message: ""
        };
    },

    async mounted() {
        await this.loadInterviews();
    },

    methods: {
        async loadInterviews() {
            try {
                const response = await getStudentInterviews();
                this.interviews = response.data.interviews;
            } catch (error) {
                this.message = error.response?.data?.message || "Failed to load interviews";
            } finally {
                this.loading = false;
            }
        },

        statusClass(status) {
            if (status === "selected") {
                return "bg-success";
            }

            if (status === "shortlisted") {
                return "bg-warning text-dark";
            }

            if (status === "rejected") {
                return "bg-danger";
            }

            if (status === "blocked") {
                return "bg-secondary";
            }

            return "bg-primary";
        },

        formatDateTime(date) {
            if (!date) {
                return "-";
            }

            return new Date(date).toLocaleString();
        },

        capitalize(value) {
            if (!value) {
                return "";
            }

            return value.charAt(0).toUpperCase() + value.slice(1);
        }
    }
};
</script>