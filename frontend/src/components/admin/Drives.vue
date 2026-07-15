<template>
    <div>
        <h3>Placement Drives</h3>

        <div class="card shadow mt-3">
            <table class="table">
                <thead>
                    <tr>
                        <th>Title</th>
                        <th>Company</th>
                        <th>Applicants</th>
                        <th>Deadline</th>
                        <th>Status</th>
                        <th>Action</th>
                    </tr>
                </thead>

                <tbody>
                    <tr v-for="drive in drives" :key="drive.id" >
                        <td>{{ drive.title }}</td>
                        <td>{{ drive.company_name }}</td>
                        <td>{{ drive.total_applications }}</td>
                        <td>{{ formatDate(drive.deadline) }}</td>
                        <td>{{ drive.status }}</td>

                        <td>
                            <RouterLink 
                                class="btn btn-info btn-sm me-1"
                                :to="`/admin/drive/${drive.id}`">
                                View
                            </RouterLink>

                            <button
                                v-if="drive.status === 'Pending' || drive.status === 'rejected'"
                                class="btn btn-success btn-sm me-1"
                                @click="approve(drive.id)">
                                Approve
                            </button>

                            <button
                                v-if="drive.status === 'Pending' || drive.status === 'approved'"
                                class="btn btn-warning btn-sm me-1"
                                @click="reject(drive.id)">
                                Reject
                            </button>

                            <button
                                v-if="drive.status === 'approved'"
                                class="btn btn-danger btn-sm"
                                @click="block(drive.id)">
                                Block
                            </button>

                            <button
                                v-if="drive.status === 'blocked'"
                                class="btn btn-success btn-sm"
                                @click="unblock(drive.id)">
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
    getDrives,
    approveDrive,
    rejectDrive,
    blockDrive,
    unblockDrive,
} from "../../services/admin";

export default {
    data() {
        return {
            drives: [],
        };
    },

    methods: {
        async loadDrives() {
            const response = await getDrives();
            this.drives = response.data.drives;
        },

        async approve(id) {
            await approveDrive(id);
            this.loadDrives();
        },

        async reject(id) {
            await rejectDrive(id);
            this.loadDrives();
        },

        async block(id) {
            await blockDrive(id);
            this.loadDrives();
        },

        async unblock(id) {
            await unblockDrive(id);
            this.loadDrives();
        },

        formatDate(date){

            if (!date) {
                return "";
            }

            return new Date(date).toLocaleDateString("en-GB");

        },
        
    },

    mounted() {
        this.loadDrives();
    },
};
</script>