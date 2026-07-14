<template>
    <div>
        <h3>Student Details</h3>

        <div class="card shadow p-4" v-if="student">
            <p>
                <b>Name :</b> {{ student.full_name }}
            </p>

            <p>
                <b>Email :</b> {{ student.email }}
            </p>

            <p>
                <b>Roll :</b> {{ student.roll_no }}
            </p>

            <p>
                <b>Department :</b> {{ student.department }}
            </p>

            <p>
                <b>CGPA :</b> {{ student.cgpa }}
            </p>

            <p>
                <b>Status :</b>
                {{ student.is_blacklisted ? "Blacklisted" : "Active" }}
            </p>

            <a
            :href="`http://127.0.0.1:5000${student.resume_url}`"
            target="_blank"
            class="btn btn-primary">
            View Resume
            </a>
        </div>
    </div>
</template>

<script>
import { getStudent } from "../../services/admin";

export default {
    data() {
        return {
            student: null,
        };
    },

    async mounted() {
        const response = await getStudent(
            this.$route.params.id
        );

        this.student = response.data.student;
    },
};
</script>