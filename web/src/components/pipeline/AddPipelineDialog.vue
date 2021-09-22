<template>
    <v-dialog v-model="value" persistent max-width="600px">
        <v-card>
            <v-card-title>
                <span class="text-h5">
                    {{ updateMode ? "Update Pipeline" : "New Pipeline" }}
                </span>
            </v-card-title>
            <v-card-text>
                <v-form v-model="inputValid">
                    <v-container>
                        <v-row>
                            <v-col cols="12">
                                <v-text-field
                                    v-model="id"
                                    label="ID*"
                                    hint="WARNING: Leading and trailing spaces will be deleted from the input."
                                    persistent-hint
                                    :rules="[
                                        () => !!id || 'This field is required',
                                        emptyIDCheck,
                                        noWhitespaceIDCheck,
                                    ]"
                                    :error-messages="errorMessages"
                                    @input="uniqueIDCheck()"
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
                </v-form>
                <small>*indicates required field</small>
            </v-card-text>
            <v-card-actions>
                <v-spacer></v-spacer>
                <v-btn 
                    color="grey" 
                    text
                    @click.stop="cancel()"
                >
                    Cancel
                </v-btn>
                <v-btn 
                    color="primary" 
                    text 
                    :disabled="!inputValid"
                    @click.stop="accept()"
                >
                    {{ updateMode ? "Update" : "Create" }}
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
import { Prop, Watch } from "vue-property-decorator";
import * as api from "@/data/api";
import { isMetaPipelineIdAvailable } from "@/api";

/**
 * Main component of the pipeline list layout for the Web UI.
 */
@Component({
    name: "AddPipelineDialog",
    components: {
        PipelineCard,
        Pagination,
    },
})
export default class PipelinesLayout extends Vue {
    /**
     * The current MetaPipeline
     * If this is not null, the dialog is in new mode
     * Otherwise it is in update mode
     */
    @Prop({ default: null, type: Object })
    currentMetaPipelineSummary!: api.MetaPipelineSummary | null;

    /**
     * Controls if the dialog is open
     */
    @Prop()
    value!: boolean;

    /**
     * Id of the MetaPipeline
     */
    private id = "";
    /**
     * Description of the MetaPipeline
     */
    private description = "";
    /**
     * Error messages for id input
     */
    private errorMessages: string[] = [];
    /**
     * Is the id valid
     */
    private inputValid = false;

    /**
     * Trimmed id
     */
    private get trimmedId(): string {
        return this.id.trim();
    }

    /**
     * Returns true if this dialog is in update mode
     */
    private get updateMode(): boolean {
        return this.currentMetaPipelineSummary != null;
    }

    /**
     * Called after mount
     */
    mounted(): void {
        this.currentMetaPipelineSummaryChanged();
    }

    /**
     * Watches the current meta pipeline and update id and description if necessary
     */
    @Watch("currentMetaPipelineSummary", { deep: true })
    private currentMetaPipelineSummaryChanged(): void {
        this.id = this.currentMetaPipelineSummary?.id ?? "";
        this.description = this.currentMetaPipelineSummary?.description ?? "";
    }

    /**
     * Checks whether the specified pipeline id is already taken.
     */
    private async uniqueIDCheck(): Promise<void> {
        if (this.trimmedId != this.currentMetaPipelineSummary?.id && !await isMetaPipelineIdAvailable(this.trimmedId)) {
            this.errorMessages = ["This id is not available"];
        } else {
            this.errorMessages = [];
        }
    }

    /**
     * Checks whether the id input field is empty.
     */
    private emptyIDCheck(): boolean | string {
        return this.trimmedId != "" || "The id must not be blank or empty";
    }

    /**
     * Checks that the id does not contain whitespace
     */
    private noWhitespaceIDCheck(): boolean | string {
        return !/\s/.test(this.trimmedId) || "The id must not contain whitespace characters";
    }

    /**
     * Called when a new MetaPipeline should be crated or the existing updated
     */
    private accept(): void {
        this.$emit("accept", {
            id: this.id,
            description: this.description
        });
    }

    /**
     * Called when the dialog is canceled
     */
    private cancel(): void {
        this.$emit("cancel");
    }
}
</script>


<style>
</style>