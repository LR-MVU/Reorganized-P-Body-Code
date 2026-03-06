/*
 Image J macro to detect all spots above a threshold value for
 all images meeting a specifc naming criteria within the selected
 directory. 
 To Use:
 - Ensure Conds matches subdirectories to loop through for each condition
 - Set thresholds to a reasonably low value (If too low program will take 
 	quite long to perform)
 - Run program
 - You will be prompted to select the working directory
 
 Output:
 - .csv file containing spot position and intensity
 - These .csv files will be used in the next step of the progrsm to set the P-body intensity threshold for each condition
*/

// ------------------------------------------------------------------------------

wds = getDir("Choose Directory");
// Enter list of folder names to find image data
Conds = newArray("Dox+_8HR/","Dox+_10HR/");
// Channel For P-bodies you want to analyze
PbodyChan = "640S";
// Max number of images used to determine intensity thresholds of P-bodies
max_image = 5;
// Enter minimum intensity threshold for each folder
thresholds = 200;

// ------------------------------------------------------------------------------

//Loop through each folder
for (j=0; j<Conds.length; j++){
	wd = wds + Conds[j];
	od = wd + "/SpotDetect/"; //output directory name
	File.makeDirectory(od)
	
	thresh = thresholds;
	Files = getFileList(wd);
	print(Conds[j]);
	
	// filter for file names with containing identifier
	chanFiles = newArray();
	pattern = ".*"+ PbodyChan + ".*";
	for(i=0; i<Files.length; i++){
		if (matches(Files[i], pattern)){ 
			chanFiles=Array.concat(chanFiles, Files[i]);
		}
	}
	
	limit = chanFiles.length;
	if (limit > max_image)
    	limit = max_image;
    	
	// Loop through i files. (5 should be sufficient)
	for (i=0; i < limit; i++){
		if (matches(chanFiles[i], pattern)){
			open(wd + chanFiles[i]);
			img = getTitle();
			selectImage(img);
			//Run peak finder plugin
			run("3D Maxima Finder", "minimmum=&thresh radiusxy=8 radiusz=2 noise=&thresh");
			//Save output
			saveAs("Results", od + "seeds_" + substring(chanFiles[i],0,lengthOf(chanFiles[i])-4) + ".csv");
			close("Results");
			close("*");
		}
	}
}

