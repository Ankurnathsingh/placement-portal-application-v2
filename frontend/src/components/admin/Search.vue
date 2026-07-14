<template>
    <div>
        <h3>Search</h3>

        <div class="card shadow p-4">
            <div class="row">
                <div class="col-md-3">
                    <select class="form-select" v-model="type">
                        <option value="student">
                            Student
                        </option>

                        <option value="company">
                            Company
                        </option>
                    </select>
                </div>

                <div class="col-md-7">
                    <input
                        class="form-control"
                        placeholder="Search..."
                        v-model="query"
                        @keyup.enter="search" />
                </div>

                <div class="col-md-2">
                    <button
                        class="btn btn-primary w-100"
                        @click="search" >
                        Search
                    </button>
                </div>
            </div>
        </div>

        <div class="card shadow mt-4" v-if="results.length" >
            <table class="table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Email</th>
                        <th></th>
                    </tr>
                </thead>

                <tbody>
                    <tr v-for="item in results" :key="item.id">
                        <td>{{ item.id }}</td>
                        <td>{{ item.full_name }}</td>
                        <td>{{ item.email }}</td>

                        <td>
                            <RouterLink
                                v-if="type === 'student'"
                                class="btn btn-info btn-sm"
                                :to="`/admin/student/${item.id}`" >
                                View
                            </RouterLink>

                            <RouterLink
                                v-else
                                class="btn btn-info btn-sm"
                                :to="`/admin/company/${item.id}`" >
                                View
                            </RouterLink>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
</template>

<script>
import { searchAdmin } from "../../services/admin";

export default {
    data() {
        return {
            type: "student",
            query: "",
            results: [],
        };
    },

    methods: {
        async search() {
            const response = await searchAdmin(
                this.type,
                this.query
            );

            this.results = response.data.results;
        },
    },
};
</script>