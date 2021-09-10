<template>
    <v-dialog
        v-model="addPipelineDialog"
        persistent
        max-width="600px"
    >
        <template
            v-slot:activator="{ on: dialog, attrs }"
        >
            <v-tooltip top>
                <template
                    v-slot:activator="{
                        on: tooltip,
                    }"
                >
                    <v-btn
                        icon
                        color="accent"
                        v-bind="attrs"
                        v-on="{
                            ...tooltip,
                            ...dialog,
                        }"
                        x-large
                    >
                        <v-icon x-large
                            >mdi-plus-circle
                        </v-icon>
                    </v-btn>
                </template>
                <span>
                    {{ "Add New Pipeline" }}
                </span>
            </v-tooltip>
        </template>
        <v-card>
            <v-card-title>
                <span class="text-h5"
                    >New Pipeline</span
                >
            </v-card-title>
            <v-card-text>
                <v-container>
                    <v-row>
                        <v-col cols="12" sm="8" md="6">
                            <v-text-field
                                v-model="id"
                                label="ID*"
                                hint="WARNING: Spaces will be deleted from the input."
                                persistent-hint
                                :rules="[
                                    () =>
                                        !!id ||
                                        'This field is required',
                                    uniqueIDCheck,
                                    idCheck,
                                ]"
                                :error-messages="
                                    errorMessages
                                "
                                @input="emptyIDCheck"
                                required
                            ></v-text-field>
                        </v-col>
                        <v-col cols="12">
                            <v-text-field
                                v-model="description"
                                label="Description"
                                hint="Can also be added later on."
                                clearable
                            ></v-text-field>
                        </v-col>
                    </v-row>
                </v-container>
                <small>*indicates required field</small>
            </v-card-text>
            <v-card-actions>
                <v-spacer></v-spacer>
                <div
                    v-if="
                        !this.idUnique || this.idEmpty
                    "
                >
                    <v-btn
                        color="accent"
                        text
                        @click="
                            addPipelineDialog = false
                        "
                        @click.stop="addPipeline"
                        disabled
                    >
                        Create
                    </v-btn>
                </div>
                <div
                    v-if="
                        this.idUnique && !this.idEmpty
                    "
                >
                    <v-btn
                        color="accent"
                        text
                        @click="
                            addPipelineDialog = false
                        "
                        @click.stop="addPipeline"
                    >
                        Create
                    </v-btn>
                </div>
                <v-btn
                    color="grey"
                    text
                    @click="addPipelineDialog = false"
                    @click.stop="resetForm"
                >
                    Cancel
                </v-btn>
            </v-card-actions>
        </v-card>
    </v-dialog>
</template>
<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import PipelineCard from "./PipelineCard.vue";
import Pagination from "../Pagination.vue";
import exampleData, { Pipeline } from "@/data/Pipeline";

/**
 * Main component of the pipeline list layout for the Web UI.
 */
@Component({
    name: "AddPipelineDialog",
    components: {
        PipelineCard,
        Pagination
    },
})
export default class PipelinesLayout extends Vue {
    //Add Pipeline variables
    private addPipelineDialog = false;
    private id = "";
    private description = "";
    private idUnique = true;
    private idEmpty = true;
    private errorMessages = "";


    /**
     * Checks whether the specified pipeline id is already taken.
     */
    private uniqueIDCheck(): boolean {
        var trimmedID = this.id.replace(/\s/g, "");
        this.idUnique = true;

        this.pipelineData.forEach((pipeline) => {
            var trimmedExistingID = pipeline.id.replace(/\s/g, "");
            if (trimmedExistingID === trimmedID) {
                this.idUnique = false;
            }
        });

        if (!this.idUnique) {
            return false;
        }

        return true;
    }

    /**
     * Sets the error message to "ID must be unique." when there is input on the id field and this input is already taken (= not unique).
     */
    private idCheck(): boolean {
        this.errorMessages =
            this.id && !this.idUnique ? "ID must be unique." : "";
        return true;
    }

    /**
     * Checks whether the id input field is empty.
     */
    private emptyIDCheck(): boolean {
        var trimmedID = this.id.replace(/\s/g, "");

        if (trimmedID != "") {
            this.idEmpty = false;
        } else {
            this.idEmpty = true;
        }
        if (!this.idEmpty) {
            return false;
        }

        return true;
    }

    /**
     * Resets the add pipeline form.
     */
    private resetForm(): void {
        this.id = "";
        this.description = "";
        this.idEmpty = true;
    }
}
</script>


<style>
</style>