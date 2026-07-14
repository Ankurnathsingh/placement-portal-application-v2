<template>
    <div>
        <h3>Students</h3>

        <div class="card shadow mt-3">
            <table class="table table-hover mb-0">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Email</th>
                        <th>Status</th>
                        <th>Action</th>
                    </tr>
                </thead>

                <tbody>
                    <tr 
                        v-for="student in students"
                        :key="student.id">
                        
                        <td>{{ student.id }}</td>
                        <td>{{ student.full_name }}</td>
                        <td>{{ student.email }}</td>
                        <td>
                            <span class="badge" :class="student.is_blacklisted ? 'bg-danger' : 'bg-success'">
                                {{ student.is_blacklisted ? "Blacklisted" : "Active" }}
                            </span>
                        </td>
                        <td>
                            <RouterLink class="btn btn-info btn-sm" :to="`/admin/student/${student.id}`">
                                View
                            </RouterLink>
                        </td>
                        <td>
                            <button v-if="student.is_blacklisted" class="btn btn-success btn-sm" 
                            @click="activate(student.id)">
                                Activate
                            </button>

                            <button v-else class="btn btn-danger btn-sm"
                                @click="blacklist(student.id)">
                                Blacklist
                            </button>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
</template>

<script>
import { getStudents, blacklistStudent, unblacklistStudent, } from "../../services/admin";

export default {
    data() {
        return {
            students: [],
        };
    },

    methods: {
        async loadStudents() {
            const response = await getStudents();
            this.students = response.data.students;
        },

        async blacklist(id) {
            await blacklistStudent(id);
            this.loadStudents();
        },

        async activate(id) {
            await unblacklistStudent(id);
            this.loadStudents();
        },
    },

    mounted() {
        this.loadStudents();
    },
};
</script>