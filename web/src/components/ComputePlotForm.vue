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
                                    v-for="input in formInputs.default"
                                    :key="input.name"
                                >
                                    <input-renderer
                                        v-if="
                                            formInputs.default.length > 0 &&
                                            input.visible
                                        "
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
                                    v-for="input in formInputs.otherMetrics"
                                    :key="input.name"
                                >
                                    <input-renderer
                                        v-if="
                                            formInputs.otherMetrics.length >
                                                0 && input.visible
                                        "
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
import { getDataFrame } from "../components/util";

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
     * At the moment, the compute button adds a new example plot.
     * (Compute a new plot, depending on the users input.)
     */
    @Prop({ type: Function })
    compute!: void;

    //??? How do I know the ID of the data frame to be rendered? ???
    private dataFrameID?: number | null = null;
    private dataFrame?: api.DataFrame | null = null;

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
        ]);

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
     * Getter for the filled in data in the form.
     *
     * @returns a map of all filled in data in the form
     */
    get getFormData(): Map<
        string,
        string | number | boolean | string[] | number[] | boolean[]
    > {
        const formData: Map<
            string,
            string | number | boolean | string[] | number[] | boolean[]
        > = new Map();

        for (const data of this.formInputs.default) {
            formData.set(data.name, data.model);
        }

        for (const data of this.formInputs.otherMetrics) {
            formData.set(data.name, data.model);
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
            this.selectedFormInputs = form.getLineChartInputs();
        } else if (this.typeOfPlotOptions.model == "Bar Chart") {
            this.selectedFormInputs = form.getBarChart();
        } else if (this.typeOfPlotOptions.model == "Scatter Plot") {
            this.selectedFormInputs = form.getScatterPlot();
        } else if (this.typeOfPlotOptions.model == "Heat Map") {
            this.selectedFormInputs = form.getHeatMap();
        } else if (this.typeOfPlotOptions.model == "Confusion Matrix") {
            this.selectedFormInputs = form.getConfusionMatrix();
        }
    }

    /**
     * Determines the data frame which should be explored on the Web UI.
     */
    async determineDataFrame(): Promise<void> {
        if (this.dataFrameID != null) {
            this.dataFrame = await getDataFrame(this.dataFrameID);
        }
    }
}
</script>