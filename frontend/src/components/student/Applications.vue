<template>
    <div>
        <!-- PAGE HEADER -->
        <div class="d-flex justify-content-between align-items-center">
            <h3 class="mb-0">Applications</h3>

            <button
                class="btn btn-outline-primary"
                @click="exportApplications"
                :disabled="exportingCsv"
            >
                <span
                    v-if="exportingCsv"
                    class="spinner-border spinner-border-sm me-2"
                ></span>

                {{ exportingCsv ? "Preparing CSV..." : "Export CSV" }}
            </button>
        </div>

        <!-- MESSAGE -->
        <div
            v-if="message"
            class="alert mt-3"
            :class="success ? 'alert-success' : 'alert-danger'"
        >
            {{ message }}
        </div>

        <!-- LOADING -->
        <div v-if="loading" class="text-center mt-5">
            <div class="spinner-border text-primary"></div>
        </div>

        <!-- APPLICATIONS -->
        <div v-else-if="applications.length" class="card shadow mt-3">
            <!-- HEADER -->
            <div class="card-header">
                <div class="row fw-bold">
                    <div class="col-2">Company</div>
                    <div class="col-2">Applied For</div>
                    <div class="col-2">Deadline</div>
                    <div class="col-2">Applied At</div>
                    <div class="col-2">Status</div>
                    <div class="col-2">Actions</div>
                </div>
            </div>

            <!-- BODY -->
            <div class="card-body">
                <div
                    v-for="application in applications"
                    :key="application.id"
                    class="row py-2 border-bottom align-items-center"
                >
                    <!-- COMPANY -->
                    <div class="col-2">
                        <router-link
                            :to="`/student/company/${application.company_id}`"
                            class="text-decoration-none"
                        >
                            {{ application.company_name }}
                        </router-link>
                    </div>

                    <!-- DRIVE -->
                    <div class="col-2">
                        <router-link
                            :to="`/student/drives/${application.drive_id}`"
                            class="text-decoration-none"
                        >
                            {{ application.drive_title }}
                        </router-link>
                    </div>

                    <!-- DEADLINE -->
                    <div class="col-2">
                        {{ formatDate(application.deadline) }}
                    </div>

                    <!-- APPLIED AT -->
                    <div class="col-2">
                        {{ formatDate(application.applied_at) }}
                    </div>

                    <!-- STATUS -->
                    <div class="col-2">
                        <span
                            class="badge"
                            :class="statusClass(application.status)"
                        >
                            {{ capitalize(application.status) }}
                        </span>
                    </div>

                    <!-- ACTION -->
                    <div class="col-2 d-flex gap-1 flex-wrap">
                        <!-- APPLIED -->
                        <button
                            v-if="
                                application.status === 'applied'
                                && application.drive_status !== 'closed'
                            "
                            class="btn btn-sm btn-danger"
                            @click="withdraw(application.id)"
                        >
                            Withdraw
                        </button>

                        <span
                            v-else-if="
                                application.status === 'applied'
                                && application.drive_status === 'closed'
                            "
                            class="btn btn-sm btn-secondary disabled"
                        >
                            Drive Closed
                        </span>

                        <!-- BLOCKED -->
                        <span
                            v-else-if="application.status === 'blocked'"
                            class="btn btn-sm btn-secondary disabled"
                        >
                            Contact Admin
                        </span>

                        <!-- SHORTLISTED -->
                        <router-link
                            v-else-if="
                                application.status === 'shortlisted'
                                && application.interview_date
                            "
                            to="/student/interviews"
                            class="btn btn-sm btn-warning"
                        >
                            View Interview
                        </router-link>

                        <span
                            v-else-if="application.status === 'shortlisted'"
                            class="btn btn-sm btn-warning disabled"
                        >
                            Interview will be scheduled soon
                        </span>

                        <!-- REJECTED -->
                        <span
                            v-else-if="application.status === 'rejected'"
                            class="btn btn-sm btn-outline-danger disabled"
                        >
                            Application Rejected
                        </span>

                        <!-- SELECTED -->
                        <span
                            v-else-if="application.status === 'selected'"
                            class="btn btn-sm btn-success disabled"
                        >
                            Welcome on board
                        </span>
                    </div>

                    <!-- FEEDBACK -->
                    <div
                        v-if="application.feedback"
                        class="col-12 mt-2"
                    >
                        <div class="alert alert-light border mb-0 py-2">
                            <strong>Company Feedback:</strong>
                            {{ application.feedback }}
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- EMPTY -->
        <div v-else class="card text-center mt-4">
            <div class="card-body">
                <h5 class="card-title">
                    No Applications Found
                </h5>

                <p class="card-text">
                    You have not applied to any placement drives yet.
                </p>

                <router-link
                    to="/student/drives"
                    class="btn btn-primary"
                >
                    View Placement Drives
                </router-link>
            </div>
        </div>
    </div>
</template>

<script>
import {
    exportStudentApplications,
    checkCsvResult,
    getStudentApplications,
    withdrawApplication
} from "../../services/student";
import { API_BASE_URL } from "../../services/api";

export default {
    data() {
        return {
            applications: [],
            loading: true,
            message: "",
            success: false,
            exportingCsv: false
        };
    },

    async mounted() {
        await this.loadApplications();
    },

    methods: {
        async loadApplications() {
            this.loading = true;

            try {
                const response = await getStudentApplications();

                this.applications = response.data.applications;
            }
            catch (error) {
                this.message =
                    error.response?.data?.message
                    || "Failed to load applications";

                this.success = false;
            }
            finally {
                this.loading = false;
            }
        },

        async withdraw(applicationId) {
            const confirmed = confirm(
                "Are you sure you want to withdraw this application?"
            );

            if (!confirmed) {
                return;
            }

            this.message = "";
            this.success = false;

            try {
                const response = await withdrawApplication(
                    applicationId
                );

                this.message = response.data.message;
                this.success = true;

                await this.loadApplications();
            }
            catch (error) {
                this.message =
                    error.response?.data?.message
                    || "Failed to withdraw application";

                this.success = false;
            }
        },

        async exportApplications() {
            this.exportingCsv = true;
            this.message = "";
            this.success = false;

            try {
                const response =
                    await exportStudentApplications();

                const taskId = response.data.task_id;

                const interval = setInterval(
                    async () => {
                        try {
                            const result =
                                await checkCsvResult(taskId);

                            if (
                                result.data.status === "completed"
                            ) {
                                clearInterval(interval);

                                const filename =
                                    result.data.filename;

                                const token =
                                    localStorage.getItem(
                                        "access_token"
                                    );

                                const downloadResponse =
                                    await fetch(
                                        `${API_BASE_URL}/download-csv/${filename}`,
                                        {
                                            headers: {
                                                Authorization:
                                                    `Bearer ${token}`
                                            }
                                        }
                                    );

                                if (!downloadResponse.ok) {
                                    throw new Error(
                                        "CSV download failed"
                                    );
                                }

                                const blob =
                                    await downloadResponse.blob();

                                const url =
                                    window.URL.createObjectURL(
                                        blob
                                    );

                                const link =
                                    document.createElement("a");

                                link.href = url;
                                link.download = filename;

                                document.body.appendChild(link);

                                link.click();

                                link.remove();

                                window.URL.revokeObjectURL(url);

                                this.exportingCsv = false;

                                this.message =
                                    "CSV export completed successfully.";

                                this.success = true;
                            }
                            else if (
                                result.data.status === "failed"
                            ) {
                                clearInterval(interval);

                                this.exportingCsv = false;

                                this.message =
                                    "CSV export failed.";

                                this.success = false;
                            }
                        }
                        catch (error) {
                            clearInterval(interval);

                            this.exportingCsv = false;

                            this.message =
                                "Unable to check export status.";

                            this.success = false;

                            console.error(error);
                        }
                    },
                    2000
                );
            }
            catch (error) {
                this.exportingCsv = false;

                this.message =
                    error.response?.data?.message
                    || "Unable to start CSV export.";

                this.success = false;

                console.error(error);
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

        formatDate(date) {
            if (!date) {
                return "";
            }

            return new Date(date).toLocaleDateString(
                "en-GB"
            );
        },

        capitalize(value) {
            if (!value) {
                return "";
            }

            return (
                value.charAt(0).toUpperCase()
                + value.slice(1)
            );
        }
    }
};
</script>