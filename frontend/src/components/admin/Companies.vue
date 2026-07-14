<template>
    <div>
        <h3>Companies</h3>

        <div class="card shadow mt-3">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Status</th>
                        <th>View</th>
                        <th>Actions</th>
                    </tr>
                </thead>

                <tbody>
                    <tr
                        v-for="company in companies"
                        :key="company.id"
                    >
                        <td>{{ company.id }}</td>

                        <td>{{ company.full_name }}</td>

                        <td>
                            <span
                                class="badge"
                                :class="{
                                    'bg-warning': company.is_approved === null,
                                    'bg-success': company.is_approved === true,
                                    'bg-danger': company.is_approved === false,
                                    'bg-dark': company.is_blacklisted,
                                }"
                            >
                                {{ status(company) }}
                            </span>
                        </td>

                        <td>
                            <RouterLink
                                class="btn btn-info btn-sm"
                                :to="`/admin/company/${company.id}`"
                            >
                                View
                            </RouterLink>
                        </td>

                        <td>
                            <button
                                v-if="company.is_approved === null"
                                class="btn btn-success btn-sm me-1"
                                @click="approve(company.id)"
                            >
                                Approve
                            </button>

                            <button
                                v-if="company.is_approved === null"
                                class="btn btn-warning btn-sm"
                                @click="reject(company.id)"
                            >
                                Reject
                            </button>

                            <button
                                v-if="company.is_approved && !company.is_blacklisted"
                                class="btn btn-danger btn-sm"
                                @click="blacklist(company.id)"
                            >
                                Blacklist
                            </button>

                            <button
                                v-if="company.is_blacklisted"
                                class="btn btn-success btn-sm"
                                @click="activate(company.id)"
                            >
                                Activate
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
    getCompanies,
    approveCompany,
    rejectCompany,
    blacklistCompany,
    unblacklistCompany,
} from "../../services/admin";

export default {
    data() {
        return {
            companies: [],
        };
    },

    methods: {
        status(company) {
            if (company.is_blacklisted) return "Blacklisted";
            if (company.is_approved === true) return "Approved";
            if (company.is_approved === false) return "Rejected";
            return "Pending";
        },

        async loadCompanies() {
            const response = await getCompanies();
            this.companies = response.data.companies;
        },

        async approve(id) {
            await approveCompany(id);
            this.loadCompanies();
        },

        async reject(id) {
            await rejectCompany(id);
            this.loadCompanies();
        },

        async blacklist(id) {
            await blacklistCompany(id);
            this.loadCompanies();
        },

        async activate(id) {
            await unblacklistCompany(id);
            this.loadCompanies();
        },
    },

    mounted() {
        this.loadCompanies();
    },
};
</script>