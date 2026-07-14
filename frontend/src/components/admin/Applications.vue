<template>
    <div>
        <h3>Applications</h3>

        <div class="card shadow mt-3">
            <table class="table">
                <thead>
                    <tr>
                        <th>Student</th>
                        <th>Roll</th>
                        <th>Company</th>
                        <th>Drive</th>
                        <th>Status</th>
                        <th>Action</th>
                    </tr>
                </thead>

                <tbody>
                    <tr
                        v-for="application in applications"
                        :key="application.id"
                    >
                        <td>{{ application.student_name }}</td>
                        <td>{{ application.roll_no }}</td>
                        <td>{{ application.company_name }}</td>
                        <td>{{ application.drive_title }}</td>
                        <td>{{ application.status }}</td>

                        <td>
                            <button
                                v-if="application.status != 'blocked'"
                                class="btn btn-danger btn-sm"
                                @click="block(application.id)"
                            >
                                Block
                            </button>

                            <button
                                v-else
                                class="btn btn-success btn-sm"
                                @click="unblock(application.id)"
                            >
                                Unblock
                            </button>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
</template>

<script>
import {
    getApplications,
    blockApplication,
    unblockApplication,
} from "../../services/admin";

export default {
    data() {
        return {
            applications: [],
        };
    },

    methods: {
        async loadApplications() {
            const response = await getApplications();
            this.applications = response.data.applications;
        },

        async block(id) {
            await blockApplication(id);
            this.loadApplications();
        },

        async unblock(id) {
            await unblockApplication(id);
            this.loadApplications();
        },
    },

    mounted() {
        this.loadApplications();
    },
};
</script>