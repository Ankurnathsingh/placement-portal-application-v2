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

        <!-- EXPORT MESSAGE -->
        <div
            v-if="exportMessage"
            class="alert alert-success mt-3"
        >
            {{ exportMessage }}
        </div>

        <!-- EXPORT ERROR -->
        <div
            v-if="exportError"
            class="alert alert-danger mt-3"
        >
            {{ exportError }}
        </div>

        <div class="card shadow mt-3">
            <div class="card-header">
                <div class="row fw-bold">
                    <div class="col-2">Student Name</div>
                    <div class="col-2">Roll No</div>
                    <div class="col-2">Applied For</div>
                    <div class="col-1">Applied At</div>
                    <div class="col-1">Status</div>
                    <div class="col-4">Actions</div>
                </div>
            </div>

            <div class="card-body">
                <div
                    v-for="application in applications"
                    :key="application.id"
                    class="row py-2 border-bottom align-items-center"
                >
                    <div class="col-2">
                        {{ application.student_name }}
                    </div>

                    <div class="col-2">
                        {{ application.roll_no }}
                    </div>

                    <div class="col-2">
                        {{ application.drive_title }}
                    </div>

                    <div class="col-1">
                        {{ formatDate(application.applied_at) }}
                    </div>

                    <div class="col-1">
                        {{ formatStatus(application.status) }}
                    </div>

                    <div class="col-4">
                        <div
                            v-if="application.status !== 'blocked'"
                            class="d-flex gap-1 mb-2"
                        >
                            <select
                                v-model="application.new_status"
                                class="form-select form-select-sm"
                            >
                                <option value="shortlisted">
                                    Shortlisted
                                </option>

                                <option value="rejected">
                                    Rejected
                                </option>

                                <option value="selected">
                                    Selected
                                </option>
                            </select>

                            <input
                                v-model="application.new_feedback"
                                type="text"
                                class="form-control form-control-sm"
                                placeholder="Feedback"
                            >

                            <button
                                class="btn btn-sm btn-primary"
                                @click="updateStatus(application)"
                            >
                                Update
                            </button>
                        </div>

                        <div class="d-flex gap-1">
                            <RouterLink
                                :to="`/company/student/${application.student_id}`"
                                class="btn btn-sm btn-info"
                            >
                                View Student
                            </RouterLink>

                            <button
                                v-if="application.status === 'shortlisted'"
                                class="btn btn-sm btn-warning"
                                @click="toggleInterview(application)"
                            >
                                Schedule Interview
                            </button>
                        </div>

                        <!-- INTERVIEW FORM -->
                        <div
                            v-if="application.show_interview"
                            class="mt-2"
                        >
                            <input
                                v-model="application.interview_form.date"
                                type="datetime-local"
                                class="form-control form-control-sm mb-1"
                            >

                            <textarea
                                v-model="application.interview_form.details"
                                class="form-control form-control-sm mb-1"
                                placeholder="Interview details"
                            ></textarea>

                            <button
                                class="btn btn-sm btn-success"
                                @click="saveInterview(application)"
                            >
                                Save Interview
                            </button>
                        </div>

                        <!-- INTERVIEW DETAILS -->
                        <div
                            v-if="application.interview_date"
                            class="mt-2 small"
                        >
                            <strong>Interview:</strong>

                            {{ formatDateTime(
                                application.interview_date
                            ) }}

                            <br>

                            {{ application.interview_details }}
                        </div>
                    </div>
                </div>

                <p
                    v-if="applications.length === 0"
                    class="text-center text-muted my-3"
                >
                    No applications received.
                </p>
            </div>
        </div>
    </div>
</template>

<script setup>
import {
    ref,
    onMounted
} from "vue";

import {
    getCompanyApplications,
    updateApplicationStatus,
    scheduleInterview,
    exportCompanyApplications,
    checkCsvResult
} from "../../services/company";
import { API_BASE_URL } from "../../services/api";


const applications = ref([]);

const exportingCsv = ref(false);

const exportMessage = ref("");

const exportError = ref("");


const loadApplications = async () => {
    try {
        const response =
            await getCompanyApplications();

        applications.value =
            response.data.applications.map(
                application => ({
                    ...application,

                    new_status:
                        application.status === "applied"
                            ? "shortlisted"
                            : application.status,

                    new_feedback:
                        application.feedback || "",

                    show_interview: false,

                    interview_form: {
                        date: "",
                        details: ""
                    }
                })
            );
    }
    catch (error) {
        console.log(error);
    }
};


const updateStatus = async (application) => {
    try {
        await updateApplicationStatus(
            application.id,
            {
                status: application.new_status,
                feedback: application.new_feedback
            }
        );

        await loadApplications();
    }
    catch (error) {
        alert(
            error.response?.data?.message
            || "Unable to update application"
        );
    }
};


const toggleInterview = (application) => {
    application.show_interview =
        !application.show_interview;
};


const saveInterview = async (application) => {
    try {
        await scheduleInterview(
            application.id,
            {
                interview_date:
                    application.interview_form.date,

                interview_details:
                    application.interview_form.details
            }
        );

        await loadApplications();
    }
    catch (error) {
        alert(
            error.response?.data?.message
            || "Unable to schedule interview"
        );
    }
};


const exportApplications = async () => {
    exportingCsv.value = true;

    exportMessage.value = "";

    exportError.value = "";

    try {
        const response =
            await exportCompanyApplications();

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

                        exportingCsv.value = false;

                        exportMessage.value =
                            "CSV export completed successfully.";
                    }
                    else if (
                        result.data.status === "failed"
                    ) {
                        clearInterval(interval);

                        exportingCsv.value = false;

                        exportError.value =
                            "CSV export failed.";
                    }
                }
                catch (error) {
                    clearInterval(interval);

                    exportingCsv.value = false;

                    exportError.value =
                        "Unable to check export status.";

                    console.error(error);
                }
            },
            2000
        );
    }
    catch (error) {
        exportingCsv.value = false;

        exportError.value =
            error.response?.data?.message
            || "Unable to start CSV export.";

        console.error(error);
    }
};


const formatStatus = (status) => {
    if (!status) {
        return "";
    }

    return (
        status.charAt(0).toUpperCase()
        + status.slice(1)
    );
};


const formatDate = (date) => {
    if (!date) {
        return "";
    }

    return new Date(date).toLocaleDateString();
};


const formatDateTime = (date) => {
    if (!date) {
        return "";
    }

    return new Date(date).toLocaleString();
};


onMounted(loadApplications);
</script>