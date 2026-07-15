<template>
    <div>
        <h3>Applications</h3>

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
                <div v-for="application in applications" :key="application.id" class="row py-2 border-bottom align-items-center">
                    <div class="col-2">{{ application.student_name }}</div>
                    <div class="col-2">{{ application.roll_no }}</div>
                    <div class="col-2">{{ application.drive_title }}</div>
                    <div class="col-1">{{ formatDate(application.applied_at) }}</div>
                    <div class="col-1">{{ formatStatus(application.status) }}</div>

                    <div class="col-4">
                        <div v-if="application.status !== 'blocked'" class="d-flex gap-1 mb-2">
                            <select v-model="application.new_status" class="form-select form-select-sm">
                                <option value="shortlisted">Shortlisted</option>
                                <option value="rejected">Rejected</option>
                                <option value="selected">Selected</option>
                            </select>

                            <input v-model="application.new_feedback" type="text" class="form-control form-control-sm" placeholder="Feedback">

                            <button class="btn btn-sm btn-primary" @click="updateStatus(application)">Update</button>
                        </div>

                        <div class="d-flex gap-1">
                            <RouterLink :to="`/company/student/${application.student_id}`" class="btn btn-sm btn-info">View Student</RouterLink>

                            <button v-if="application.status === 'shortlisted'" class="btn btn-sm btn-warning" @click="toggleInterview(application)">
                                Schedule Interview
                            </button>
                        </div>

                        <div v-if="application.show_interview" class="mt-2">
                            <input v-model="application.interview_form.date" type="datetime-local" class="form-control form-control-sm mb-1">
                            <textarea v-model="application.interview_form.details" class="form-control form-control-sm mb-1" placeholder="Interview details"></textarea>
                            <button class="btn btn-sm btn-success" @click="saveInterview(application)">Save Interview</button>
                        </div>

                        <div v-if="application.interview_date" class="mt-2 small">
                            <strong>Interview:</strong>

                            {{ new Date(
                                application.interview_date
                            ).toLocaleString() }}

                            <br>

                            {{ application.interview_details }}

                        </div>

                        <div v-if="application.interview_date" class="mt-2 small">
                            <strong>Interview:</strong>
                            {{ formatDateTime(application.interview_date) }}
                            <br>
                            {{ application.interview_details }}
                        </div>

                    </div>
                </div>

                <p v-if="applications.length === 0" class="text-center text-muted my-3">No applications received.</p>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { getCompanyApplications, updateApplicationStatus, scheduleInterview } from "../../services/company";

const applications = ref([]);

const loadApplications = async () => {
    try {
        const response = await getCompanyApplications();

        applications.value = response.data.applications.map(application => ({
            ...application,
            new_status: application.status === "applied" ? "shortlisted" : application.status,
            new_feedback: application.feedback || "",
            show_interview: false,
            interview_form: {
                date: "",
                details: ""
            }
        }));
    }
    catch (error) {
        console.log(error);
    }
};

const updateStatus = async (application) => {
    try {
        await updateApplicationStatus(application.id, {
            status: application.new_status,
            feedback: application.new_feedback
        });

        await loadApplications();
    }
    catch (error) {
        alert(error.response?.data?.message || "Unable to update application");
    }
};

const toggleInterview = (application) => {
    application.show_interview = !application.show_interview;
};

const saveInterview = async (application) => {
    try {
        await scheduleInterview(application.id, {
            interview_date: application.interview_form.date,
            interview_details: application.interview_form.details
        });

        await loadApplications();
    }
    catch (error) {
        alert(error.response?.data?.message || "Unable to schedule interview");
    }
};

const formatStatus = (status) => {
    if (!status) {
        return "";
    }

    return status.charAt(0).toUpperCase() + status.slice(1);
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