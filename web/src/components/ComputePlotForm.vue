<template>
    <div>
        <v-form>
            <v-container fluid>
                <v-card class="pa-md-10 mx-auto">
                    <v-row>
                        <v-col
                            class="shrink"
                            xl="6"
                            lg="6"
                            md="6"
                            sm="12"
                            xs="12"
                        >
                            <v-row>
                                <v-col
                                    class="shrink"
                                    xl="6"
                                    lg="6"
                                    md="6"
                                    sm="12"
                                    xs="12"
                                >
                                    <input-renderer
                                        @currentValue="typeOfPlotInput = $event"
                                        :formInput="typeOfPlotOptions"
                                    />
                                </v-col>
                            </v-row>
                            <v-row>
                                <v-col
                                    class="shrink"
                                    xl="6"
                                    lg="6"
                                    md="6"
                                    sm="12"
                                    xs="12"
                                    v-for="input in visibleDefaultMetrics"
                                    :key="input.name"
                                >
                                    <input-renderer
                                        @currentValue="formOnChange"
                                        :formInput="input"
                                    />
                                </v-col>
                            </v-row>
                        </v-col>
                        <v-divider vertical></v-divider>
                        <v-col
                            class="shrink"
                            xl="6"
                            lg="6"
                            md="6"
                            sm="12"
                            xs="12"
                        >
                            <v-row>
                                <v-col
                                    class="shrink"
                                    xl="6"
                                    lg="6"
                                    md="6"
                                    sm="12"
                                    xs="12"
                                    v-for="input in visibleOtherMetrics"
                                    :key="input.name"
                                >
                                    <input-renderer
                                        @currentValue="formOnChange"
                                        :formInput="input"
                                    />
                                </v-col>
                            </v-row>
                        </v-col>
                    </v-row>
                    <v-row>
                        <v-col>
                            <v-btn color="accent" @click="compute"
                                >Compute</v-btn
                            >
                        </v-col>
                    </v-row>
                </v-card>
            </v-container>
        </v-form>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Prop, Watch } from "vue-property-decorator";
import Component from "vue-class-component";
import * as FormInput from "../data/FormInput";
import * as form from "../components/form";
import InputRenderer from "../components/InputRenderer.vue";
import * as api from "../data/api";
import { getExampleDataFrame } from "../data/ExampleDataFrames";

/**
 * Main component of the plots' form for the users input in Web UI.
 */
@Component({
    name: "ComputePlotForm",
    components: {
        InputRenderer,
    },
})
export default class ComputePlotForm extends Vue {
    /**
     * Available data for plot and input form rendering.
     */
    @Prop()
    dataFrame!: api.DataFrame;

    exampleDataFrame: api.DataFrame = getExampleDataFrame();

    private selectedFormInputs: {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
    } = {
        default: [],
        otherMetrics: [],
    };
    private typeOfPlotInput: FormInput.IFormInput =
        FormInput.generateAutocomplete("Type of Plot", [
            "Line Chart",
            "Bar Chart",
            "Scatter Plot",
            "Heat Map",
            "Confusion Matrix",
        ], true, true);

    /**
     * Get the data for plot computation out of the form, only if 
     * all required inputs are filled out.
     */
    compute(): void {
        if(this.isFormIncomplete()){
            this.$emit("compute", this.getFormData());
        }
    }

    /**
     * Getter for the available form inputs and controls.
     *
     * @returns the default list and the list of other metrics
     *          with the form inputs available for the current
     *          selected type of plot
     */
    get formInputs(): {
        default: FormInput.IFormInput[];
        otherMetrics: FormInput.IFormInput[];
    } {
        return this.selectedFormInputs;
    }

    /**
     * Getter for the available types of plots.
     *
     * @returns the IFormInput with type of plot
     */
    get typeOfPlotOptions(): FormInput.IFormInput {
        return this.typeOfPlotInput;
    }

    /**
     * Getter for the visible form inputs in other metrics.
     */
    get visibleOtherMetrics(): FormInput.IFormInput[] {
        return this.formInputs.otherMetrics.filter(
            (input) => input.visible == true
        );
    }

    /**
     * Getter for the visible form inputs in other metrics.
     */
    get visibleDefaultMetrics(): FormInput.IFormInput[] {
        return this.formInputs.default.filter((input) => input.visible == true);
    }

    /**
     * Checks if the form is incomplete.
     */
    isFormIncomplete(): boolean {
        let complete = true;

        for (let key of this.getFormData().keys()) {
            if (this.getFormData().get(key) == undefined || this.getFormData().get(key) == "") {
                complete = false;
            }
        }

        return complete;
    }

    /**
     * Getter for the filled in data in the form.
     *
     * @returns a map of all filled in data in the form
     */
    getFormData(): Map<
        string,
        string | number | boolean | string[] | number[] | boolean[]
    > {
        const formData: Map<
            string,
            string | number | boolean | string[] | number[] | boolean[]
        > = new Map();

        formData.set(this.typeOfPlotOptions.name, this.typeOfPlotOptions.model);

        for (const data of this.formInputs.default) {
            if (data.visible) {
                formData.set(data.name, data.model);
            }
        }

        for (const data of this.formInputs.otherMetrics) {
            if (data.visible) {
                formData.set(data.name, data.model);
            }
        }

        return formData;
    }

    /**
     * Adjust the form if the values change.
     *
     * @param input which value has changed
     */
    formOnChange(input: FormInput.IFormInput): void {
        if (input.parent) {
            FormInput.changeChildVisibility(input, this.formInputs);
        }
    }

    /**
     * Changes the displayed form, depending on the selected type of plot.
     */
    @Watch("typeOfPlotOptions.model")
    selectFormType(): void {
        if (this.typeOfPlotOptions.model == "Line Chart") {
            this.selectedFormInputs = form.getLineChartInputs(
                this.exampleDataFrame
            );
        } else if (this.typeOfPlotOptions.model == "Bar Chart") {
            this.selectedFormInputs = form.getBarChart(this.exampleDataFrame);
        } else if (this.typeOfPlotOptions.model == "Scatter Plot") {
            this.selectedFormInputs = form.getScatterPlot(
                this.exampleDataFrame
            );
        } else if (this.typeOfPlotOptions.model == "Heat Map") {
            this.selectedFormInputs = form.getHeatMap(this.exampleDataFrame);
        } else if (this.typeOfPlotOptions.model == "Confusion Matrix") {
            this.selectedFormInputs = form.getConfusionMatrix(
                this.exampleDataFrame
            );
        } else {
            this.selectedFormInputs = {
                default: [],
                otherMetrics: [],
            };
        }
    }
}
</script>