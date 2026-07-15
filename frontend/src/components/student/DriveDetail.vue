<template>
    <div>
        <h3>Placement Drive Details</h3>

        <!-- MESSAGE -->
        <div v-if="message" class="alert mt-3" :class="success ? 'alert-success' : 'alert-danger'">
            {{ message }}
        </div>

        <!-- LOADING -->
        <div v-if="loading" class="text-center mt-5">
            <div class="spinner-border text-primary"></div>
        </div>

        <!-- DRIVE -->
        <div v-else-if="drive" class="card shadow mt-3" style="max-width: 600px;">
            <div class="card-header bg-primary text-white">
                <h5 class="mb-0">{{ drive.title }}</h5>

                <small>
                    Company:
                    <router-link :to="`/student/company/${drive.company_id}`" class="text-white">
                        {{ drive.company_name }}
                    </router-link>
                </small>
            </div>

            <div class="card-body">
                <p>
                    <strong>Job Description:</strong>
                    {{ drive.job_description }}
                </p>

                <p>
                    <strong>Location:</strong>
                    {{ drive.job_location }}
                </p>

                <p>
                    <strong>Salary Package:</strong>
                    {{ drive.salary_package }}
                </p>

                <p>
                    <strong>Job Type:</strong>
                    {{ drive.job_type }}
                </p>

                <p>
                    <strong>Minimum CGPA:</strong>
                    {{ drive.min_cgpa }}
                </p>

                <p>
                    <strong>Application Deadline:</strong>
                    {{ formatDate(drive.deadline) }}
                </p>

                <p>
                    <strong>Required Skills:</strong>
                    {{ drive.required_skills }}
                </p>

                <p>
                    <strong>Required Experience:</strong>
                    {{ drive.required_experience }}
                </p>

                <p>
                    <strong>Benefits:</strong>
                    <span v-if="drive.benefits">{{ drive.benefits }}</span>
                    <span v-else class="text-muted">Not specified</span>
                </p>

                <p>
                    <strong>Status:</strong>
                    <span class="badge" :class="statusClass">{{ displayStatus }}</span>
                </p>

                <!-- APPLICATION STATUS -->
                <div v-if="drive.application" class="alert mt-3" :class="applicationAlertClass(drive.application.status)">
                    <strong>Application Status:</strong>
                    {{ capitalize(drive.application.status) }}
                </div>

                <!-- ACTIONS -->
                <div class="d-flex justify-content-center gap-2 mt-4">
                    <router-link to="/student/drives" class="btn btn-secondary">
                        Back
                    </router-link>

                    <!-- EXISTING APPLICATION -->
                    <template v-if="drive.application">
                        <button
                            v-if="drive.application.status === 'applied' && drive.status !== 'closed'"
                            class="btn btn-danger"
                            @click="withdraw"
                        >
                            Withdraw Application
                        </button>

                        <router-link v-else to="/student/applications" class="btn btn-primary">
                            View Application
                        </router-link>
                    </template>

                    <!-- NO APPLICATION -->
                    <template v-else>
                        <button v-if="canApply" class="btn btn-success" @click="apply">
                            Apply
                        </button>

                        <span v-else-if="!cgpaEligible" class="btn btn-secondary disabled">
                            Not Eligible
                        </span>

                        <span v-else-if="deadlinePassed" class="btn btn-secondary disabled">
                            Deadline Passed
                        </span>

                        <span v-else-if="drive.status === 'closed'" class="btn btn-secondary disabled">
                            Applications Closed
                        </span>
                    </template>
                </div>
            </div>
        </div>

        <div v-else class="alert alert-danger mt-3">
            Placement drive could not be loaded.
        </div>
    </div>
</template>

<script>
import { getStudentDrive, applyToDrive, withdrawApplication } from "../../services/student";

export default {
    data() {
        return {
            drive: null,
            studentCgpa: 0,
            loading: true,
            message: "",
            success: false
        };
    },

    computed: {
        cgpaEligible() {
            if (!this.drive) {
                return false;
            }

            return this.studentCgpa >= this.drive.min_cgpa;
        },

        deadlinePassed() {
            if (!this.drive) {
                return false;
            }

            const deadline = new Date(this.drive.deadline + "T23:59:59");
            return new Date() > deadline;
        },

        canApply() {
            if (!this.drive) {
                return false;
            }

            return (
                this.drive.status === "approved" &&
                this.cgpaEligible &&
                !this.deadlinePassed &&
                !this.drive.application
            );
        },

        displayStatus() {
            if (this.drive?.status === "approved" && this.deadlinePassed) {
                return "Deadline Passed";
            }

            return this.capitalize(this.drive?.status);
        },

        statusClass() {
            if (this.drive?.status === "approved" && !this.deadlinePassed) {
                return "bg-success";
            }

            if (this.deadlinePassed) {
                return "bg-secondary";
            }

            if (this.drive?.status === "closed") {
                return "bg-secondary";
            }

            return "bg-dark";
        }
    },

    async mounted() {
        await this.loadDrive();
    },

    methods: {
        async loadDrive() {
            this.loading = true;

            try {
                const response = await getStudentDrive(this.$route.params.id);
                this.drive = response.data.drive;
                this.studentCgpa = response.data.student_cgpa;
            } catch (error) {
                this.message = error.response?.data?.message || "Failed to load placement drive";
                this.success = false;
            } finally {
                this.loading = false;
            }
        },

        async apply() {
            this.message = "";
            this.success = false;

            try {
                const response = await applyToDrive(this.drive.id);
                this.message = response.data.message;
                this.success = true;
                await this.loadDrive();
            } catch (error) {
                this.message = error.response?.data?.message || "Failed to submit application";
                this.success = false;
            }
        },

        async withdraw() {
            const confirmed = confirm("Are you sure you want to withdraw this application?");

            if (!confirmed) {
                return;
            }

            this.message = "";
            this.success = false;

            try {
                const response = await withdrawApplication(this.drive.application.id);
                this.message = response.data.message;
                this.success = true;
                await this.loadDrive();
            } catch (error) {
                this.message = error.response?.data?.message || "Failed to withdraw application";
                this.success = false;
            }
        },

        applicationAlertClass(status) {
            if (status === "selected") {
                return "alert-success";
            }

            if (status === "shortlisted") {
                return "alert-warning";
            }

            if (status === "rejected") {
                return "alert-danger";
            }

            if (status === "blocked") {
                return "alert-secondary";
            }

            return "alert-info";
        },

        formatDate(date) {
            if (!date) {
                return "-";
            }

            return new Date(date + "T00:00:00").toLocaleDateString();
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