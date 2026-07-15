<template>
    <div>
        <h3>Placement Drives</h3>

        <!-- SEARCH INFORMATION -->
        <div v-if="hasSearch" class="alert alert-info mt-3 d-flex justify-content-between align-items-center">
            <span>
                Showing results for <strong>{{ searchLabel }}:</strong> {{ searchValue }}
            </span>

            <button class="btn btn-sm btn-outline-primary" @click="clearSearch">Clear Search</button>
        </div>

        <!-- MESSAGE -->
        <div v-if="message" class="alert mt-3" :class="success ? 'alert-success' : 'alert-danger'">
            {{ message }}
        </div>

        <!-- LOADING -->
        <div v-if="loading" class="text-center mt-5">
            <div class="spinner-border text-primary"></div>
        </div>

        <!-- DRIVES -->
        <div v-else-if="drives.length" class="card mt-3">
            <!-- HEADER -->
            <div class="card-header">
                <div class="row fw-bold">
                    <div class="col-2">Title</div>
                    <div class="col-2">Company</div>
                    <div class="col-2">Applicants</div>
                    <div class="col-2">Deadline</div>
                    <div class="col-2">Status</div>
                    <div class="col-2">Action</div>
                </div>
            </div>

            <!-- BODY -->
            <div class="card-body">
                <div v-for="drive in drives" :key="drive.id" class="row py-2 border-bottom align-items-center" :class="driveRowClass(drive)">
                    <!-- TITLE -->
                    <div class="col-2">{{ drive.title }}</div>

                    <!-- COMPANY -->
                    <div class="col-2">
                        <router-link :to="`/student/company/${drive.company_id}`" class="text-decoration-none">
                            {{ drive.company_name }}
                        </router-link>
                    </div>

                    <!-- APPLICANTS -->
                    <div class="col-2">{{ drive.total_applications }}</div>

                    <!-- DEADLINE -->
                    <div class="col-2">{{ formatDate(drive.deadline) }}</div>

                    <!-- STATUS -->
                    <div class="col-2">{{ driveStatus(drive) }}</div>

                    <!-- ACTION -->
                    <div class="col-2 d-flex gap-1 flex-wrap">
                        <router-link :to="`/student/drives/${drive.id}`" class="btn btn-sm btn-info">
                            View
                        </router-link>

                        <!-- EXISTING APPLICATION -->
                        <template v-if="drive.application">
                            <!-- APPLIED -->
                            <button
                                v-if="drive.application.status === 'applied' && drive.status !== 'closed'"
                                class="btn btn-sm btn-danger"
                                @click="withdraw(drive.application.id)"
                            >
                                Withdraw
                            </button>

                            <!-- BLOCKED -->
                            <span v-else-if="drive.application.status === 'blocked'" class="btn btn-sm btn-secondary disabled">
                                Contact Admin
                            </span>

                            <!-- SHORTLISTED -->
                            <span v-else-if="drive.application.status === 'shortlisted'" class="btn btn-sm btn-warning disabled">
                                Shortlisted
                            </span>

                            <!-- REJECTED -->
                            <span v-else-if="drive.application.status === 'rejected'" class="btn btn-sm btn-outline-danger disabled">
                                Rejected
                            </span>

                            <!-- SELECTED -->
                            <span v-else-if="drive.application.status === 'selected'" class="btn btn-sm btn-success disabled">
                                Selected
                            </span>

                            <!-- FALLBACK -->
                            <span v-else class="btn btn-sm btn-secondary disabled">
                                {{ capitalize(drive.application.status) }}
                            </span>
                        </template>

                        <!-- NO APPLICATION -->
                        <template v-else>
                            <!-- APPLY -->
                            <button v-if="canApply(drive)" class="btn btn-sm btn-success" @click="apply(drive.id)">
                                Apply
                            </button>

                            <!-- CGPA NOT ELIGIBLE -->
                            <span v-else-if="!cgpaEligible(drive)" class="btn btn-sm btn-secondary disabled">
                                Not Eligible
                            </span>

                            <!-- DEADLINE PASSED -->
                            <span v-else-if="deadlinePassed(drive)" class="btn btn-sm btn-secondary disabled">
                                Deadline Passed
                            </span>

                            <!-- CLOSED -->
                            <span v-else-if="drive.status === 'closed'" class="btn btn-sm btn-secondary disabled">
                                Closed
                            </span>
                        </template>
                    </div>
                </div>
            </div>
        </div>

        <!-- NO DRIVES -->
        <div v-else class="card text-center mt-4">
            <div class="card-body">
                <h5 class="card-title">No Placement Drives Found</h5>
                <p class="card-text">There are no matching placement drives.</p>
            </div>
        </div>
    </div>
</template>

<script>
import { getStudentDrives, applyToDrive, withdrawApplication } from "../../services/student";

export default {
    data() {
        return {
            drives: [],
            studentCgpa: 0,
            loading: true,
            message: "",
            success: false
        };
    },

    computed: {
        hasSearch() {
            return Boolean(
                this.$route.query.company ||
                this.$route.query.position ||
                this.$route.query.skills
            );
        },

        searchLabel() {
            if (this.$route.query.company) {
                return "Company";
            }

            if (this.$route.query.position) {
                return "Position";
            }

            if (this.$route.query.skills) {
                return "Skills";
            }

            return "";
        },

        searchValue() {
            return (
                this.$route.query.company ||
                this.$route.query.position ||
                this.$route.query.skills ||
                ""
            );
        }
    },

    watch: {
        "$route.query": {
            deep: true,
            handler() {
                this.loadDrives();
            }
        }
    },

    async mounted() {
        await this.loadDrives();
    },

    methods: {
        async loadDrives() {
            this.loading = true;
            this.message = "";

            try {
                const response = await getStudentDrives(this.$route.query);
                this.drives = response.data.drives;
                this.studentCgpa = response.data.student_cgpa;
            } catch (error) {
                this.message = error.response?.data?.message || "Failed to load placement drives";
                this.success = false;
            } finally {
                this.loading = false;
            }
        },

        cgpaEligible(drive) {
            return this.studentCgpa >= drive.min_cgpa;
        },

        deadlinePassed(drive) {
            const deadline = new Date(drive.deadline + "T23:59:59");
            return new Date() > deadline;
        },

        canApply(drive) {
            return (
                drive.status === "approved" &&
                this.cgpaEligible(drive) &&
                !this.deadlinePassed(drive) &&
                !drive.application
            );
        },

        async apply(driveId) {
            this.message = "";
            this.success = false;

            try {
                const response = await applyToDrive(driveId);
                this.message = response.data.message;
                this.success = true;
                await this.loadDrives();
            } catch (error) {
                this.message = error.response?.data?.message || "Failed to submit application";
                this.success = false;
            }
        },

        async withdraw(applicationId) {
            const confirmed = confirm("Are you sure you want to withdraw this application?");

            if (!confirmed) {
                return;
            }

            this.message = "";
            this.success = false;

            try {
                const response = await withdrawApplication(applicationId);
                this.message = response.data.message;
                this.success = true;
                await this.loadDrives();
            } catch (error) {
                this.message = error.response?.data?.message || "Failed to withdraw application";
                this.success = false;
            }
        },

        clearSearch() {
            this.$router.push("/student/drives");
        },

        driveStatus(drive) {
            if (drive.status === "approved" && this.deadlinePassed(drive)) {
                return "Deadline Passed";
            }

            return this.capitalize(drive.status);
        },

        driveRowClass(drive) {
            if (drive.status === "approved") {
                return "status-approved";
            }

            if (drive.status === "closed") {
                return "status-blacklisted";
            }

            return "";
        },

        formatDate(date){

            if (!date) {
                return "";
            }

            return new Date(date).toLocaleDateString("en-GB");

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

<style scoped>
.status-approved {
    background-color: #e6f9ed;
}

.status-rejected {
    background-color: #fdeaea;
}

.status-blacklisted {
    background-color: #f2f2f2;
}

.status-pending {
    background-color: #ffffff;
}
</style>